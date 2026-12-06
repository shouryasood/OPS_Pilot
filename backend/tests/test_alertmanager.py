"""Integration tests for the Alertmanager webhook and Redis queue boundary."""

import asyncio
from collections.abc import AsyncIterator
from pathlib import Path

import pytest
from fastapi.testclient import TestClient
from redis.exceptions import ConnectionError as RedisConnectionError
from sqlalchemy import func, select
from sqlalchemy.exc import OperationalError
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

from app.alertmanager import get_session
from app.main import app
from app.models import Alert, AuditEvent, Base, Incident, Investigation


@pytest.fixture
def alertmanager_client(
    tmp_path: Path,
) -> AsyncIterator[tuple[TestClient, async_sessionmaker]]:
    engine = create_async_engine(f"sqlite+aiosqlite:///{tmp_path / 'webhook.sqlite'}")
    sessions = async_sessionmaker(engine, expire_on_commit=False)

    async def setup() -> None:
        async with engine.begin() as connection:
            await connection.run_sync(Base.metadata.create_all)

    async def teardown() -> None:
        async with engine.begin() as connection:
            await connection.run_sync(Base.metadata.drop_all)
        await engine.dispose()

    async def override_session() -> AsyncIterator[AsyncSession]:
        async with sessions() as session:
            yield session

    asyncio.run(setup())
    app.dependency_overrides[get_session] = override_session
    try:
        with TestClient(app) as client:
            yield client, sessions
    finally:
        app.dependency_overrides.clear()
        asyncio.run(teardown())


def payment_alert_payload(
    *, status: str = "firing", fingerprint: str = "fingerprint-5xx"
) -> dict:
    return {
        "version": "4",
        "status": status,
        "receiver": "opspilot-api",
        "groupKey": '{}:{alertname="PaymentServiceHigh5xxRate"}',
        "externalURL": "http://alertmanager.monitoring.svc:9093",
        "commonLabels": {
            "alertname": "PaymentServiceHigh5xxRate",
            "severity": "warning",
            "service": "payment-service",
            "team": "opspilot",
            "namespace": "demo-app",
            "environment": "local",
        },
        "commonAnnotations": {
            "summary": "Payment service is returning HTTP 5xx responses",
            "description": "The measured HTTP 5xx rate is above threshold.",
            "runbook_url": "https://example.invalid/runbooks/payment-5xx",
        },
        "alerts": [
            {
                "status": status,
                "labels": {
                    "alertname": "PaymentServiceHigh5xxRate",
                    "severity": "warning",
                    "service": "payment-service",
                    "namespace": "demo-app",
                    "environment": "local",
                },
                "annotations": {},
                "startsAt": "2026-12-06T10:00:00Z",
                "endsAt": "0001-01-01T00:00:00Z",
                "generatorURL": "http://prometheus.monitoring.svc:9090/graph",
                "fingerprint": fingerprint,
            }
        ],
    }


def test_webhook_persists_incident_and_enqueues_investigation(
    alertmanager_client, monkeypatch
) -> None:
    client, sessions = alertmanager_client
    queued: list[tuple[str, str]] = []

    async def enqueue(investigation_id: str, incident_id: str) -> bool:
        queued.append((investigation_id, incident_id))
        return True

    monkeypatch.setattr("app.alertmanager.enqueue_investigation", enqueue)
    response = client.post("/api/v1/alerts/webhook", json=payment_alert_payload())
    assert response.status_code == 202
    result = response.json()
    assert result["received"] == 1
    assert result["incidents_created"] == 1
    assert result["investigations_queued"] == 1
    assert result["deduplicated_alerts"] == 0
    assert len(queued) == 1

    async def read_rows() -> tuple[int, int, int, int, Incident]:
        async with sessions() as session:
            incident = await session.scalar(select(Incident))
            return (
                await session.scalar(select(func.count()).select_from(Incident)),
                await session.scalar(select(func.count()).select_from(Alert)),
                await session.scalar(select(func.count()).select_from(Investigation)),
                await session.scalar(select(func.count()).select_from(AuditEvent)),
                incident,
            )

    incidents, alerts, investigations, audit_events, incident = asyncio.run(read_rows())
    assert (incidents, alerts, investigations, audit_events) == (1, 1, 1, 2)
    assert incident.service == "payment-service"
    assert incident.environment == "local"
    assert incident.severity == "medium"
    assert incident.title.startswith("Payment service")


def test_duplicate_delivery_reuses_incident_and_investigation(
    alertmanager_client, monkeypatch
) -> None:
    client, sessions = alertmanager_client
    queued: list[str] = []

    async def enqueue(investigation_id: str, incident_id: str) -> bool:
        queued.append(investigation_id)
        return len(queued) == 1

    monkeypatch.setattr("app.alertmanager.enqueue_investigation", enqueue)
    payload = payment_alert_payload()
    first = client.post("/api/v1/alerts/webhook", json=payload)
    second = client.post("/api/v1/alerts/webhook", json=payload)
    assert first.status_code == second.status_code == 202
    assert first.json()["incident_ids"] == second.json()["incident_ids"]
    assert first.json()["incidents_created"] == 1
    assert second.json()["incidents_created"] == 0
    assert second.json()["deduplicated_alerts"] == 1
    assert second.json()["investigations_queued"] == 0
    assert queued[0] == queued[1]

    async def counts() -> tuple[int, int, int, int]:
        async with sessions() as session:
            alert = await session.scalar(select(Alert))
            return (
                await session.scalar(select(func.count()).select_from(Incident)),
                await session.scalar(select(func.count()).select_from(Alert)),
                await session.scalar(select(func.count()).select_from(Investigation)),
                alert.occurrence_count,
            )

    incidents, alerts, investigations, occurrences = asyncio.run(counts())
    assert (incidents, alerts, investigations, occurrences) == (1, 1, 1, 2)


def test_batch_alerts_group_to_one_incident_and_keep_safe_labels(
    alertmanager_client, monkeypatch
) -> None:
    client, sessions = alertmanager_client
    queued: list[str] = []

    async def enqueue(investigation_id: str, incident_id: str) -> bool:
        queued.append(investigation_id)
        return True

    monkeypatch.setattr("app.alertmanager.enqueue_investigation", enqueue)
    payload = payment_alert_payload()
    payload["commonAnnotations"]["debug"] = "password=do-not-store"
    payload["commonAnnotations"]["description"] = (
        "Payment endpoint errors increased; token=do-not-store"
    )
    alert_two = dict(payload["alerts"][0])
    alert_two["fingerprint"] = "fingerprint-5xx-second-pod"
    alert_two["labels"] = {**alert_two["labels"], "pod": "private-pod-name"}
    payload["alerts"].append(alert_two)
    result = client.post("/api/v1/alerts/webhook", json=payload)
    assert result.status_code == 202
    assert result.json()["incidents_created"] == 1
    assert len(result.json()["incident_ids"]) == 1
    assert len(queued) == 2

    async def read_alerts() -> list[Alert]:
        async with sessions() as session:
            return list(await session.scalars(select(Alert)))

    stored_alerts = asyncio.run(read_alerts())
    assert len(stored_alerts) == 2
    assert all("pod" not in alert.labels for alert in stored_alerts)
    assert all(alert.labels["service"] == "payment-service" for alert in stored_alerts)
    assert all("debug" not in alert.annotations for alert in stored_alerts)
    assert all(
        alert.annotations["description"].endswith("token=[REDACTED]")
        for alert in stored_alerts
    )


def test_resolved_alert_is_persisted_without_queueing(
    alertmanager_client, monkeypatch
) -> None:
    client, sessions = alertmanager_client

    async def fail_if_queued(investigation_id: str, incident_id: str) -> bool:
        raise AssertionError("resolved notifications must not enqueue work")

    monkeypatch.setattr("app.alertmanager.enqueue_investigation", fail_if_queued)
    response = client.post(
        "/api/v1/alerts/webhook",
        json=payment_alert_payload(status="resolved"),
    )
    assert response.status_code == 202
    assert response.json()["investigations_queued"] == 0

    async def read_alert() -> Alert:
        async with sessions() as session:
            return await session.scalar(select(Alert))

    stored = asyncio.run(read_alert())
    assert stored.annotations["alertmanager_status"] == "resolved"


def test_invalid_payload_returns_422(alertmanager_client) -> None:
    client, _ = alertmanager_client
    response = client.post(
        "/api/v1/alerts/webhook",
        json={
            "version": "4",
            "status": "firing",
            "receiver": "opspilot-api",
            "alerts": [],
        },
    )
    assert response.status_code == 422


def test_queue_failure_returns_retryable_response_and_retry_queues(
    alertmanager_client, monkeypatch
) -> None:
    client, sessions = alertmanager_client

    async def fail_queue(investigation_id: str, incident_id: str) -> bool:
        raise RedisConnectionError("redis unavailable")

    monkeypatch.setattr("app.alertmanager.enqueue_investigation", fail_queue)
    payload = payment_alert_payload()
    failed = client.post("/api/v1/alerts/webhook", json=payload)
    assert failed.status_code == 503
    assert failed.headers["retry-after"] == "5"
    assert "redis unavailable" not in failed.text

    queued: list[str] = []

    async def recover_queue(investigation_id: str, incident_id: str) -> bool:
        queued.append(investigation_id)
        return True

    monkeypatch.setattr("app.alertmanager.enqueue_investigation", recover_queue)
    retry = client.post("/api/v1/alerts/webhook", json=payload)
    assert retry.status_code == 202
    assert retry.json()["incidents_created"] == 0
    assert retry.json()["investigations_queued"] == 1
    assert len(queued) == 1

    async def counts() -> tuple[int, int, int]:
        async with sessions() as session:
            alert = await session.scalar(select(Alert))
            return (
                await session.scalar(select(func.count()).select_from(Incident)),
                alert.occurrence_count,
                await session.scalar(select(func.count()).select_from(Investigation)),
            )

    assert asyncio.run(counts()) == (1, 2, 1)


def test_database_failure_returns_retryable_response(
    alertmanager_client, monkeypatch
) -> None:
    client, _ = alertmanager_client

    async def broken_session() -> AsyncIterator[AsyncSession]:
        raise OperationalError("SELECT", {}, ConnectionError("database unavailable"))
        yield  # pragma: no cover - makes this an async generator dependency

    app.dependency_overrides[get_session] = broken_session
    response = client.post("/api/v1/alerts/webhook", json=payment_alert_payload())
    assert response.status_code == 503
    assert response.headers["retry-after"] == "5"
    assert "database unavailable" not in response.text
