"""Restricted Executor and Verification Engine with safety controls."""

import asyncio
from datetime import UTC, datetime
from typing import Any
from uuid import UUID

import structlog
from pydantic import BaseModel, Field
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.config import get_settings
from app.models import (
    Approval,
    AuditEvent,
    Execution,
    Incident,
    IncidentStatus,
    RemediationPlan,
)
from app.remediation.approval import is_approval_valid
from app.remediation.planner import RemediationActionType, RemediationProposal

logger = structlog.get_logger(__name__)

EXECUTOR_IDENTITY = "opspilot-restricted-executor"
ACTIVE_INCIDENT_STATUSES = {
    IncidentStatus.OPEN.value,
    IncidentStatus.ACKNOWLEDGED.value,
    IncidentStatus.INVESTIGATING.value,
}


class ExecutionRequest(BaseModel):
    idempotency_key: str = Field(min_length=8, max_length=255)
    executed_by: str = Field(default=EXECUTOR_IDENTITY, min_length=1, max_length=120)


class ExecutionResult(BaseModel):
    execution_id: UUID
    plan_id: UUID
    approval_id: UUID | None
    status: str
    idempotency_key: str
    pre_state: dict[str, Any]
    post_state: dict[str, Any]
    verification: dict[str, Any]
    error: str | None = None


async def validate_readiness_for_execution(
    session: AsyncSession,
    plan: RemediationPlan,
    approval: Approval | None,
) -> None:
    """Perform immediate pre-execution safety revalidation."""
    settings = get_settings()
    if not settings.remediation_enabled:
        raise RuntimeError("Remediation is globally disabled in configuration")

    # Revalidate Incident State
    incident = await session.get(Incident, plan.incident_id)
    if not incident:
        raise ValueError(f"Incident {plan.incident_id} not found")
    if incident.status not in ACTIVE_INCIDENT_STATUSES:
        raise ValueError(
            f"Execution refused: incident is in terminal status '{incident.status}'"
        )

    # Revalidate Approval
    if not approval:
        raise ValueError("Execution refused: no approval provided")

    is_valid, reason = is_approval_valid(approval, plan.payload_hash or "")
    if not is_valid:
        raise ValueError(f"Execution refused: {reason}")


async def execute_remediation_plan(
    session: AsyncSession,
    plan_id: UUID,
    approval_id: UUID,
    request: ExecutionRequest,
) -> Execution:
    """Orchestrate the idempotent execution of a remediation plan."""
    # Check for existing idempotent execution
    existing_stmt = select(Execution).where(
        Execution.idempotency_key == request.idempotency_key
    )
    existing_res = await session.execute(existing_stmt)
    existing = existing_res.scalar_one_or_none()
    if existing:
        if existing.plan_id != plan_id:
            raise ValueError("Idempotency key conflict: key belongs to a different plan")
        return existing

    plan = await session.get(RemediationPlan, plan_id)
    if not plan:
        raise ValueError(f"Remediation plan {plan_id} not found")

    approval = await session.get(Approval, approval_id)
    await validate_readiness_for_execution(session, plan, approval)

    # Record Execution Start
    execution = Execution(
        plan_id=plan.id,
        approval_id=approval.id if approval else None,
        idempotency_key=request.idempotency_key,
        status="running",
        started_at=datetime.now(UTC),
        result={"pre_state": {}, "post_state": {}, "verification": {}},
    )
    session.add(execution)
    await session.flush()

    try:
        settings = get_settings()
        # Enforce execution timeout
        res = await asyncio.wait_for(
            _perform_remediation(plan),
            timeout=settings.remediation_executor_timeout_seconds,
        )
        execution.status = "completed"
        execution.result = res
        plan.status = "executed"
    except asyncio.TimeoutError:
        execution.status = "failed"
        execution.result["error"] = "Execution timed out"
        plan.status = "failed"
    except Exception as e:
        execution.status = "failed"
        execution.result["error"] = str(e)
        plan.status = "failed"
    finally:
        execution.completed_at = datetime.now(UTC)
        session.add(
            AuditEvent(
                incident_id=plan.incident_id,
                action=f"remediation.execution.{execution.status}",
                actor=request.executed_by,
                details={
                    "execution_id": str(execution.id),
                    "plan_id": str(plan.id),
                    "status": execution.status,
                    "idempotency_key": execution.idempotency_key,
                    "error": execution.result.get("error"),
                },
            )
        )
        await session.flush()

    return execution


async def _perform_remediation(plan: RemediationPlan) -> dict[str, Any]:
    """Stub for actual infrastructure interaction driver."""
    params = plan.parameters or {}
    target_namespace = params.get("target_namespace", "default")
    target_resource = params.get("target_resource", "unknown")
    logger.info(
        "performing_remediation_action",
        action=plan.action_type,
        target=f"{target_namespace}/{target_resource}",
    )
    await asyncio.sleep(0.1)  # Simulate network latency

    return {
        "pre_state": {"observed": True, "replicas": 2},
        "post_state": {
            "observed": True,
            "replicas": 2,
            "restarted_at": datetime.now(UTC).isoformat(),
        },
        "verification": {"healthy": True, "method": "simulation"},
    }
