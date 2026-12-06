"""Database-backed tests for incident persistence and lifecycle behavior."""

import asyncio
from pathlib import Path

import pytest
from alembic import command
from alembic.config import Config
from fastapi.testclient import TestClient
from sqlalchemy import inspect
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine

from app.incidents import get_session
from app.main import app
from app.models import Base, Execution, Incident, IncidentStatus, RemediationPlan


def test_incident_api_persists_deduplicates_and_transitions(tmp_path: Path) -> None:
    database_url = f"sqlite+aiosqlite:///{tmp_path / 'api.sqlite'}"
    engine = create_async_engine(database_url)
    test_sessions = async_sessionmaker(engine, expire_on_commit=False)

    async def setup() -> None:
        async with engine.begin() as connection:
            await connection.run_sync(Base.metadata.create_all)

    async def teardown() -> None:
        async with engine.begin() as connection:
            await connection.run_sync(Base.metadata.drop_all)
        await engine.dispose()

    async def override_session():
        async with test_sessions() as session:
            yield session

    asyncio.run(setup())
    app.dependency_overrides[get_session] = override_session
    payload = {
        "dedup_key": "payments:latency:local",
        "title": "Payment latency elevated",
        "service": "payment-service",
        "environment": "local",
        "severity": "high",
    }
    try:
        with TestClient(app) as client:
            created = client.post("/api/v1/incidents", json=payload)
            duplicate = client.post("/api/v1/incidents", json=payload)
            assert created.status_code == 201
            assert duplicate.status_code == 200
            assert duplicate.json()["id"] == created.json()["id"]
            incident_id = created.json()["id"]
            assert client.get(f"/api/v1/incidents/{incident_id}").status_code == 200
            assert len(client.get("/api/v1/incidents").json()) == 1

            changed = client.post(
                f"/api/v1/incidents/{incident_id}/transitions",
                json={"status": "investigating", "actor": "test"},
            )
            assert changed.status_code == 200
            assert changed.json()["status"] == IncidentStatus.INVESTIGATING.value
            invalid = client.post(
                f"/api/v1/incidents/{incident_id}/transitions",
                json={"status": "closed"},
            )
            assert invalid.status_code == 409
    finally:
        app.dependency_overrides.clear()
        asyncio.run(teardown())


def test_alert_fingerprint_deduplicates_and_increments_occurrence(
    tmp_path: Path,
) -> None:
    engine = create_async_engine(f"sqlite+aiosqlite:///{tmp_path / 'alerts.sqlite'}")
    sessions = async_sessionmaker(engine, expire_on_commit=False)

    async def setup() -> None:
        async with engine.begin() as connection:
            await connection.run_sync(Base.metadata.create_all)

    async def teardown() -> None:
        async with engine.begin() as connection:
            await connection.run_sync(Base.metadata.drop_all)
        await engine.dispose()

    async def override_session():
        async with sessions() as session:
            yield session

    asyncio.run(setup())
    app.dependency_overrides[get_session] = override_session
    alert = {
        "fingerprint": "sha256:stable-alert-fingerprint",
        "dedup_key": "payments:http-5xx:local",
        "title": "Payment service HTTP errors",
        "service": "payment-service",
        "environment": "local",
        "severity": "critical",
        "labels": {"alertname": "PaymentHigh5xxRate"},
        "annotations": {"summary": "Elevated 5xx rate"},
    }
    try:
        with TestClient(app) as client:
            first = client.post("/api/v1/incidents/alerts", json=alert)
            second = client.post("/api/v1/incidents/alerts", json=alert)
            assert first.status_code == 200
            assert first.json()["deduplicated"] is False
            assert second.status_code == 200
            assert second.json()["deduplicated"] is True
            assert second.json()["alert_occurrences"] == 2
            assert second.json()["incident"]["id"] == first.json()["incident"]["id"]
    finally:
        app.dependency_overrides.clear()
        asyncio.run(teardown())


def test_execution_idempotency_constraint(tmp_path: Path) -> None:
    engine = create_async_engine(
        f"sqlite+aiosqlite:///{tmp_path / 'constraints.sqlite'}"
    )

    async def check() -> None:
        async with engine.begin() as connection:
            await connection.run_sync(Base.metadata.create_all)
        sessions = async_sessionmaker(engine, expire_on_commit=False)
        async with sessions() as session:
            incident = Incident(
                dedup_key="constraint-test",
                title="Constraint test",
                service="test",
                environment="local",
                severity="low",
            )
            plan = RemediationPlan(
                incident=incident,
                action_type="manual",
                summary="Test only",
            )
            session.add(plan)
            await session.flush()
            session.add(Execution(plan_id=plan.id, idempotency_key="same-operation"))
            await session.commit()
            session.add(Execution(plan_id=plan.id, idempotency_key="same-operation"))
            with pytest.raises(IntegrityError):
                await session.commit()
            await session.rollback()
        await engine.dispose()

    asyncio.run(check())


def test_alembic_upgrade_creates_domain_schema(tmp_path: Path, monkeypatch) -> None:
    backend_dir = Path(__file__).resolve().parents[1]
    db_path = tmp_path / "migration.sqlite"
    monkeypatch.setenv(
        "OPSPILOT_BACKEND_DATABASE_URL", f"sqlite+aiosqlite:///{db_path}"
    )
    config = Config(str(backend_dir / "alembic.ini"))
    config.set_main_option("script_location", str(backend_dir / "migrations"))
    command.upgrade(config, "head")

    from sqlalchemy import create_engine

    sync_engine = create_engine(f"sqlite:///{db_path}")
    try:
        names = set(inspect(sync_engine).get_table_names())
        assert "alembic_version" in names
        assert "backend_metadata" in names
        assert {
            "incidents",
            "alerts",
            "investigations",
            "evidence",
            "root_cause_hypotheses",
            "remediation_plans",
            "approvals",
            "executions",
            "audit_events",
        }.issubset(names)
        assert Incident.__tablename__ == "incidents"
        assert Execution.__table__.constraints
    finally:
        sync_engine.dispose()
