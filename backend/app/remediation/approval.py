"""Approval controller: binding, expiry, role checks, and self-approval prevention."""

from datetime import UTC, datetime, timedelta
from typing import Literal
from uuid import UUID

import structlog
from pydantic import BaseModel, Field
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.config import get_settings
from app.models import Approval, AuditEvent, RemediationPlan

logger = structlog.get_logger(__name__)

ALLOWED_APPROVER_ROLES = {"sre", "incident_commander", "admin", "platform_lead"}
PROHIBITED_APPROVERS = {"ai", "claude", "system", "assistant", "bot", "auto"}


class ApprovalDecisionRequest(BaseModel):
    decision: Literal["approved", "rejected"]
    decided_by: str = Field(min_length=1, max_length=120)
    approver_role: str = Field(min_length=1, max_length=50)
    rationale: str | None = Field(default=None, max_length=1000)
    payload_hash: str = Field(min_length=64, max_length=64)


class RevocationRequest(BaseModel):
    revoked_by: str = Field(min_length=1, max_length=120)
    revoker_role: str = Field(min_length=1, max_length=50)
    rationale: str = Field(min_length=1, max_length=1000)


def check_approver_identity(
    decided_by: str,
    approver_role: str,
    requested_by: str | None = None,
) -> None:
    norm_user = decided_by.strip().lower()
    norm_role = approver_role.strip().lower()

    if any(norm_user.startswith(p) or norm_user == p for p in PROHIBITED_APPROVERS):
        raise ValueError(
            f"AI/System entity '{decided_by}' cannot approve remediation actions. "
            "Human approval required."
        )

    if requested_by and norm_user == requested_by.strip().lower():
        raise ValueError(
            "Self-approval prohibited: approver cannot be the same entity as requester"
        )

    if norm_role not in ALLOWED_APPROVER_ROLES:
        raise ValueError(
            f"Role '{approver_role}' not authorized to approve remediation. "
            f"Allowed roles: {sorted(ALLOWED_APPROVER_ROLES)}"
        )


async def create_approval_request(
    session: AsyncSession,
    plan_id: UUID,
    requested_by: str,
) -> Approval:
    """Create a pending approval record for a remediation plan."""
    plan = await session.get(RemediationPlan, plan_id)
    if not plan:
        raise ValueError(f"Remediation plan {plan_id} not found")

    if not plan.payload_hash:
        raise ValueError("Plan lacks validated payload_hash; cannot request approval")

    approval = Approval(
        plan_id=plan.id,
        requested_by=requested_by,
        decision="pending",
        payload_hash=plan.payload_hash,
    )
    plan.status = "awaiting_approval"
    session.add(approval)
    await session.flush()
    return approval


async def process_approval_decision(
    session: AsyncSession,
    approval_id: UUID,
    request: ApprovalDecisionRequest,
) -> Approval:
    """Evaluate and record an approval or rejection decision."""
    stmt = (
        select(Approval)
        .where(Approval.id == approval_id)
        .with_for_update()
    )
    result = await session.execute(stmt)
    approval = result.scalar_one_or_none()

    if not approval:
        raise ValueError(f"Approval {approval_id} not found")

    if approval.decision != "pending":
        raise ValueError(f"Approval {approval_id} already decided as '{approval.decision}'")

    plan = await session.get(RemediationPlan, approval.plan_id)
    if not plan:
        raise ValueError(f"Remediation plan {approval.plan_id} not found")

    check_approver_identity(
        decided_by=request.decided_by,
        approver_role=request.approver_role,
        requested_by=approval.requested_by,
    )

    if plan.payload_hash != request.payload_hash:
        plan.status = "proposed"
        raise ValueError(
            f"Approval payload hash mismatch! Plan: {plan.payload_hash}, "
            f"Request: {request.payload_hash}. Approval invalidated due to plan changes."
        )

    now = datetime.now(UTC)
    settings = get_settings()
    approval.decided_by = request.decided_by
    approval.approver_role = request.approver_role
    approval.decision = request.decision
    approval.rationale = request.rationale
    approval.decided_at = now
    approval.payload_hash = plan.payload_hash

    if request.decision == "approved":
        approval.expires_at = now + timedelta(
            minutes=settings.remediation_approval_expiry_minutes
        )
        plan.status = "approved"
    else:
        approval.expires_at = None
        plan.status = "rejected"

    session.add(
        AuditEvent(
            incident_id=plan.incident_id,
            action=f"remediation.approval.{request.decision}",
            actor=request.decided_by,
            details={
                "approval_id": str(approval.id),
                "plan_id": str(plan.id),
                "approver_role": request.approver_role,
                "payload_hash": approval.payload_hash,
                "expires_at": approval.expires_at.isoformat() if approval.expires_at else None,
                "rationale": request.rationale,
            },
        )
    )

    await session.flush()
    return approval


async def revoke_approval(
    session: AsyncSession,
    approval_id: UUID,
    request: RevocationRequest,
) -> Approval:
    """Revoke an existing approved approval prior to execution."""
    stmt = (
        select(Approval)
        .where(Approval.id == approval_id)
        .with_for_update()
    )
    result = await session.execute(stmt)
    approval = result.scalar_one_or_none()

    if not approval:
        raise ValueError(f"Approval {approval_id} not found")

    if approval.decision != "approved":
        raise ValueError(f"Cannot revoke approval with status '{approval.decision}'")

    if approval.revoked_at is not None:
        raise ValueError("Approval is already revoked")

    check_approver_identity(
        decided_by=request.revoked_by,
        approver_role=request.revoker_role,
    )

    now = datetime.now(UTC)
    approval.revoked_at = now
    approval.revoked_by = request.revoked_by
    approval.rationale = (
        f"{approval.rationale or ''} [REVOKED by {request.revoked_by}: {request.rationale}]"
    ).strip()

    plan = await session.get(RemediationPlan, approval.plan_id)
    if plan and plan.status == "approved":
        plan.status = "cancelled"

    session.add(
        AuditEvent(
            incident_id=plan.incident_id if plan else None,
            action="remediation.approval.revoked",
            actor=request.revoked_by,
            details={
                "approval_id": str(approval.id),
                "plan_id": str(approval.plan_id),
                "revoked_at": now.isoformat(),
                "rationale": request.rationale,
            },
        )
    )

    await session.flush()
    return approval


def is_approval_valid(
    approval: Approval,
    expected_payload_hash: str,
) -> tuple[bool, str]:
    """Check whether an approval is valid, bound to exact hash, unexpired, and not revoked."""
    if approval.decision != "approved":
        return False, f"Approval decision is '{approval.decision}', not 'approved'"

    if approval.revoked_at is not None:
        return False, f"Approval was revoked at {approval.revoked_at.isoformat()}"

    now = datetime.now(UTC)
    if approval.expires_at is None or now > approval.expires_at:
        return False, "Approval has expired"

    if approval.payload_hash != expected_payload_hash:
        return False, (
            f"Approval hash mismatch: approval is bound to {approval.payload_hash}, "
            f"current plan hash is {expected_payload_hash}"
        )

    return True, "Approval is valid and active"
