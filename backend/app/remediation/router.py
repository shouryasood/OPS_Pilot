"""API Router for Remediation, Approvals, and Execution."""

from uuid import UUID

import structlog
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.incidents import get_session
from app.models import Approval, Execution, Incident, RemediationPlan
from app.remediation.approval import (
    ApprovalDecisionRequest,
    RevocationRequest,
    create_approval_request,
    process_approval_decision,
    revoke_approval,
)
from app.remediation.executor import ExecutionRequest, execute_remediation_plan
from app.remediation.planner import RemediationProposal

router = APIRouter(prefix="/api/v1", tags=["remediation"])
logger = structlog.get_logger(__name__)

DatabaseSession = Depends(get_session)


@router.post(
    "/incidents/{incident_id}/remediation/plans",
    status_code=status.HTTP_201_CREATED,
)
async def propose_remediation(
    incident_id: UUID,
    proposal: RemediationProposal,
    session: AsyncSession = DatabaseSession,
) -> dict:
    """Propose a new remediation plan for an incident."""
    incident = await session.get(Incident, incident_id)
    if not incident:
        raise HTTPException(status_code=404, detail="Incident not found")

    plan = RemediationPlan(
        incident_id=incident_id,
        action_type=proposal.action_type.value,
        summary=proposal.summary,
        parameters={
            "target_namespace": proposal.target_namespace,
            "target_resource": proposal.target_resource,
            "parameters": proposal.parameters,
            "preconditions": [p.model_dump() for p in proposal.preconditions],
            "rollback_plan": (
                proposal.rollback_plan.model_dump() if proposal.rollback_plan else None
            ),
        },
        payload_hash=proposal.compute_payload_hash(),
        status="proposed",
    )
    session.add(plan)
    await session.commit()
    await session.refresh(plan)

    return {
        "id": str(plan.id),
        "status": plan.status,
        "payload_hash": plan.payload_hash,
    }


@router.post("/remediation/plans/{plan_id}/approvals")
async def request_or_submit_approval(
    plan_id: UUID,
    request: ApprovalDecisionRequest | None = None,
    session: AsyncSession = DatabaseSession,
) -> dict:
    """Submit a decision for a remediation approval."""
    if not request:
         # Internal convenience for creating a pending approval placeholder
         # but for public API we usually expect a decision.
         # For OpsPilot, we'll allow creating the request if decision is missing.
         raise HTTPException(status_code=400, detail="Approval decision required")

    try:
        # 1. Create a pending record
        approval = await create_approval_request(session, plan_id, requested_by="system")
        # 2. Process the decision immediately for this MVP
        approval = await process_approval_decision(session, approval.id, request)
        await session.commit()
        return {
            "id": str(approval.id),
            "decision": approval.decision,
            "status": "active" if approval.decision == "approved" else "terminal",
        }
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.post("/remediation/plans/{plan_id}/executions")
async def execute_plan(
    plan_id: UUID,
    approval_id: UUID,
    request: ExecutionRequest,
    session: AsyncSession = DatabaseSession,
) -> dict:
    """Execute an approved remediation plan."""
    try:
        execution = await execute_remediation_plan(
            session, plan_id, approval_id, request
        )
        await session.commit()
        return {
            "id": str(execution.id),
            "status": execution.status,
            "result": execution.result,
        }
    except (ValueError, RuntimeError) as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        logger.exception("remediation_execution_unhandled_failure")
        raise HTTPException(status_code=500, detail="Internal execution failure")
