"""Unit tests for remediation planning, approval controller, and restricted executor."""

from datetime import UTC, datetime, timedelta
from uuid import uuid4

import pytest
import pytest_asyncio
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine
from sqlalchemy.orm import sessionmaker

from app.config import get_settings
from app.models import Approval, Base, Incident, RemediationPlan
from app.remediation.approval import (
    ApprovalDecisionRequest,
    RevocationRequest,
    check_approver_identity,
    create_approval_request,
    process_approval_decision,
    revoke_approval,
)
from app.remediation.executor import ExecutionRequest, execute_remediation_plan
from app.remediation.planner import (
    Precondition,
    RemediationActionType,
    RemediationProposal,
)


@pytest.fixture
def mock_settings(monkeypatch):
    settings = get_settings()
    monkeypatch.setattr(settings, "remediation_enabled", True)
    return settings


@pytest_asyncio.fixture
async def db_session():
    engine = create_async_engine("sqlite+aiosqlite:///:memory:", echo=False)
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    async_session = sessionmaker(
        engine, class_=AsyncSession, expire_on_commit=False
    )
    async with async_session() as session:
        yield session
    await engine.dispose()
