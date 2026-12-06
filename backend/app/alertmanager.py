"""Alertmanager webhook validation, persistence, deduplication, and queueing."""

import asyncio
import hashlib
import json
import re
from datetime import UTC, datetime
from typing import Annotated, Literal
from uuid import NAMESPACE_URL, UUID, uuid5

import structlog
from fastapi import APIRouter, Depends, HTTPException, Response, status
from pydantic import BaseModel, ConfigDict, Field, field_validator
from redis.exceptions import RedisError
from sqlalchemy import select
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.ext.asyncio import AsyncSession

from app.config import get_settings
from app.incidents import get_session
from app.models import Alert, AuditEvent, Incident, Investigation
from app.queue import enqueue_investigation

router = APIRouter(prefix="/api/v1/alerts", tags=["alertmanager"])
logger = structlog.get_logger("opspilot.alertmanager")
DatabaseSession = Annotated[AsyncSession, Depends(get_session)]

SAFE_LABELS = {
    "alertname",
    "cluster",
    "environment",
    "job",
    "namespace",
    "scenario",
    "service",
    "severity",
    "team",
}
SAFE_ANNOTATIONS = {"summary", "description", "runbook_url"}
LABEL_KEY = re.compile(r"^[a-zA-Z_][a-zA-Z0-9_]*$")
SECRET_PATTERN = re.compile(
    r"(?i)\b(password|passwd|token|secret|api[_-]?key)\s*[:=]\s*[^\s,;]+"
)
SEVERITY_ORDER = {"low": 0, "medium": 1, "high": 2, "critical": 3}
SEVERITY_MAP = {
    "critical": "critical",
    "error": "high",
    "warning": "medium",
    "info": "low",
    "low": "low",
    "medium": "medium",
    "high": "high",
}


class AlertmanagerAlert(BaseModel):
    model_config = ConfigDict(extra="ignore", populate_by_name=True)

    status: Literal["firing", "resolved"] | None = None
    labels: dict[str, str] = Field(min_length=1, max_length=50)
    annotations: dict[str, str] = Field(default_factory=dict, max_length=50)
    starts_at: datetime = Field(alias="startsAt")
    ends_at: datetime | None = Field(default=None, alias="endsAt")
    fingerprint: str | None = Field(default=None, min_length=1, max_length=255)
    generator_url: str | None = Field(
        default=None, alias="generatorURL", max_length=2048
    )

    @field_validator("starts_at", "ends_at")
    @classmethod
    def normalize_timestamp(cls, value: datetime | None) -> datetime | None:
        if value is None:
            return None
        if value.tzinfo is None:
            return value.replace(tzinfo=UTC)
        return value.astimezone(UTC)

    @field_validator("labels", "annotations")
    @classmethod
    def validate_string_map(cls, value: dict[str, str]) -> dict[str, str]:
        for key, item in value.items():
            if len(key) > 128 or not LABEL_KEY.fullmatch(key):
                raise ValueError(
                    "label and annotation keys must be valid and <=128 chars"
                )
            if len(item) > 4096:
                raise ValueError("label and annotation values must be <=4096 chars")
        return value


class AlertmanagerWebhook(BaseModel):
    model_config = ConfigDict(extra="ignore", populate_by_name=True)

    version: str = Field(default="4", max_length=16)
    status: Literal["firing", "resolved"]
    receiver: str = Field(min_length=1, max_length=120)
    group_key: str | None = Field(default=None, alias="groupKey", max_length=512)
    external_url: str | None = Field(default=None, alias="externalURL", max_length=2048)
    group_labels: dict[str, str] = Field(default_factory=dict, alias="groupLabels")
    common_labels: dict[str, str] = Field(default_factory=dict, alias="commonLabels")
    common_annotations: dict[str, str] = Field(
        default_factory=dict, alias="commonAnnotations"
    )
    alerts: list[AlertmanagerAlert] = Field(min_length=1, max_length=100)


class AlertmanagerWebhookResult(BaseModel):
    status: Literal["accepted"] = "accepted"
    received: int
    deduplicated_alerts: int
    incidents_created: int
    investigations_queued: int
    incident_ids: list[UUID]


def normalize_metadata(
    labels: dict[str, str], annotations: dict[str, str]
) -> tuple[dict[str, str], dict[str, str]]:
    normalized_labels = {
        key.strip().lower(): value.strip()[:256]
        for key, value in labels.items()
        if key.strip().lower() in SAFE_LABELS and value.strip()
    }
    normalized_annotations: dict[str, str] = {}
    for raw_key, raw_value in annotations.items():
        key = raw_key.strip().lower()
        value = SECRET_PATTERN.sub(r"\1=[REDACTED]", raw_value.strip())
        if key in SAFE_ANNOTATIONS and value:
            normalized_annotations[key] = value[:1000]
    return normalized_labels, normalized_annotations


def stable_fingerprint(alert: AlertmanagerAlert, labels: dict[str, str]) -> str:
    source = alert.fingerprint or json.dumps(
        labels, sort_keys=True, separators=(",", ":")
    )
    digest = hashlib.sha256(source.encode("utf-8")).hexdigest()
    return f"am:{digest}"


def incident_dedup_key(labels: dict[str, str], fingerprint: str) -> str:
    settings = get_settings()
    service = labels.get("service") or labels.get("job") or "unknown-service"
    environment = labels.get("environment") or settings.environment
    alert_name = labels.get("alertname") or fingerprint
    stable_dimensions = {
        "alertname": alert_name,
        "environment": environment,
        "namespace": labels.get("namespace", ""),
        "scenario": labels.get("scenario", ""),
        "service": service,
    }
    digest = hashlib.sha256(
        json.dumps(stable_dimensions, sort_keys=True, separators=(",", ":")).encode()
    ).hexdigest()
    return f"alertmanager:{digest}"


def investigation_id_for(fingerprint: str, starts_at: datetime) -> UUID:
    """Return a stable task ID for duplicate deliveries of the same firing."""
    episode = starts_at.astimezone(UTC).isoformat()
    return uuid5(NAMESPACE_URL, f"opspilot:alert:{fingerprint}:{episode}")


def _severity(labels: dict[str, str]) -> str:
    return SEVERITY_MAP.get(labels.get("severity", "").lower(), "medium")


def _title(labels: dict[str, str], annotations: dict[str, str]) -> str:
    title = (
        annotations.get("summary") or labels.get("alertname") or "Alertmanager alert"
    )
    return title[:300]


def _description(annotations: dict[str, str]) -> str | None:
    description = annotations.get("description")
    return description[:4000] if description else None


@router.post(
    "/webhook",
    response_model=AlertmanagerWebhookResult,
    status_code=status.HTTP_202_ACCEPTED,
    summary="Receive an Alertmanager notification",
)
async def receive_alertmanager_webhook(
    payload: AlertmanagerWebhook,
    response: Response,
    session: DatabaseSession,
) -> AlertmanagerWebhookResult:
    incident_ids: list[UUID] = []
    investigation_jobs: dict[UUID, UUID] = {}
    deduplicated = 0
    incidents_created = 0
    now = datetime.now(UTC)

    try:
        async with session.begin():
            for incoming in payload.alerts:
                merged_labels = {**payload.common_labels, **incoming.labels}
                merged_annotations = {
                    **payload.common_annotations,
                    **incoming.annotations,
                }
                labels, annotations = normalize_metadata(
                    merged_labels, merged_annotations
                )
                fingerprint = stable_fingerprint(incoming, labels)
                dedup_key = incident_dedup_key(labels, fingerprint)
                firing_status = incoming.status or payload.status
                service = (
                    labels.get("service") or labels.get("job") or "unknown-service"
                )
                environment = labels.get("environment") or get_settings().environment
                severity = _severity(labels)

                alert_record = await session.scalar(
                    select(Alert)
                    .where(Alert.fingerprint == fingerprint)
                    .with_for_update()
                )
                is_duplicate = alert_record is not None
                if is_duplicate:
                    deduplicated += 1
                    alert_record.occurrence_count += 1
                    alert_record.last_received_at = now
                    alert_record.labels = labels
                    alert_record.annotations = {
                        **annotations,
                        "alertmanager_status": firing_status,
                        "starts_at": incoming.starts_at.isoformat(),
                        "ends_at": (
                            incoming.ends_at.isoformat() if incoming.ends_at else ""
                        ),
                    }
                    incident = await session.get(Incident, alert_record.incident_id)
                else:
                    incident = await session.scalar(
                        select(Incident).where(Incident.dedup_key == dedup_key)
                    )
                    if incident is None:
                        incident = Incident(
                            dedup_key=dedup_key,
                            title=_title(labels, annotations),
                            description=_description(annotations),
                            service=service,
                            environment=environment,
                            severity=severity,
                        )
                        session.add(incident)
                        await session.flush()
                        incidents_created += 1
                        session.add(
                            AuditEvent(
                                incident_id=incident.id,
                                action="incident.created",
                                details={"source": "alertmanager"},
                            )
                        )
                    elif SEVERITY_ORDER[severity] > SEVERITY_ORDER.get(
                        incident.severity, 0
                    ):
                        incident.severity = severity

                    alert_record = Alert(
                        incident_id=incident.id,
                        fingerprint=fingerprint,
                        labels=labels,
                        annotations={
                            **annotations,
                            "alertmanager_status": firing_status,
                            "starts_at": incoming.starts_at.isoformat(),
                            "ends_at": (
                                incoming.ends_at.isoformat() if incoming.ends_at else ""
                            ),
                        },
                        first_received_at=now,
                        last_received_at=now,
                    )
                    session.add(alert_record)
                    session.add(
                        AuditEvent(
                            incident_id=incident.id,
                            action="alertmanager.alert_received",
                            details={
                                "fingerprint": fingerprint,
                                "alertname": labels.get("alertname"),
                                "status": firing_status,
                                "receiver": payload.receiver,
                            },
                        )
                    )

                if incident is None:
                    raise SQLAlchemyError("Alert record references a missing incident")
                if incident.id not in incident_ids:
                    incident_ids.append(incident.id)

                if firing_status == "firing":
                    investigation_id = investigation_id_for(
                        fingerprint, incoming.starts_at
                    )
                    investigation = await session.get(Investigation, investigation_id)
                    if investigation is None:
                        investigation = Investigation(
                            id=investigation_id,
                            incident_id=incident.id,
                            status="queued",
                        )
                        session.add(investigation)
                    if investigation.status in {"queued", "failed"}:
                        investigation_jobs[investigation.id] = incident.id
    except SQLAlchemyError as exc:
        await session.rollback()
        logger.warning(
            "alertmanager_database_failure",
            error_type=type(exc).__name__,
            alert_count=len(payload.alerts),
        )
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Alert delivery could not be persisted; retry the notification",
            headers={"Retry-After": "5"},
        ) from exc

    enqueued = 0
    for investigation_id, incident_id in investigation_jobs.items():
        try:
            was_enqueued = await asyncio.wait_for(
                enqueue_investigation(str(investigation_id), str(incident_id)),
                timeout=3,
            )
        except (TimeoutError, RedisError) as exc:
            logger.warning(
                "alertmanager_queue_failure",
                error_type=type(exc).__name__,
                investigation_id=str(investigation_id),
            )
            raise HTTPException(
                status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                detail=(
                    "Alert was persisted but its investigation could not be queued; "
                    "retry the notification"
                ),
                headers={"Retry-After": "5"},
            ) from exc
        if was_enqueued:
            enqueued += 1

    response.status_code = status.HTTP_202_ACCEPTED
    logger.info(
        "alertmanager_notification_accepted",
        receiver=payload.receiver,
        alerts_received=len(payload.alerts),
        deduplicated_alerts=deduplicated,
        incidents_created=incidents_created,
        investigations_enqueued=enqueued,
    )
    return AlertmanagerWebhookResult(
        received=len(payload.alerts),
        deduplicated_alerts=deduplicated,
        incidents_created=incidents_created,
        investigations_queued=enqueued,
        incident_ids=incident_ids,
    )
