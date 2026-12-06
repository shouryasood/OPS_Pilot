"""Persistence API for incident records and Alertmanager-style events."""

from datetime import UTC, datetime
from typing import Annotated, Literal
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Response, status
from pydantic import BaseModel, ConfigDict, Field
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import SessionLocal
from app.models import (
    INCIDENT_TRANSITIONS,
    Alert,
    AuditEvent,
    Incident,
    IncidentStatus,
)

router = APIRouter(prefix="/api/v1/incidents", tags=["incidents"])


async def get_session():
    async with SessionLocal() as session:
        yield session


DatabaseSession = Annotated[AsyncSession, Depends(get_session)]


class IncidentCreate(BaseModel):
    dedup_key: str = Field(min_length=1, max_length=255)
    title: str = Field(min_length=1, max_length=300)
    description: str | None = None
    service: str = Field(min_length=1, max_length=120)
    environment: str = Field(min_length=1, max_length=80)
    severity: Literal["critical", "high", "medium", "low"] = "medium"


class IncidentTransition(BaseModel):
    status: IncidentStatus
    actor: str = Field(default="api", min_length=1, max_length=120)
    rationale: str | None = Field(default=None, max_length=2000)


class AlertIngest(BaseModel):
    fingerprint: str = Field(min_length=1, max_length=255)
    dedup_key: str = Field(min_length=1, max_length=255)
    title: str = Field(min_length=1, max_length=300)
    description: str | None = None
    service: str = Field(min_length=1, max_length=120)
    environment: str = Field(min_length=1, max_length=80)
    severity: Literal["critical", "high", "medium", "low"] = "medium"
    labels: dict[str, str] = Field(default_factory=dict)
    annotations: dict[str, str] = Field(default_factory=dict)


class IncidentOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    dedup_key: str
    title: str
    description: str | None
    service: str
    environment: str
    severity: str
    status: str
    created_at: datetime
    updated_at: datetime
    resolved_at: datetime | None


class AlertIngestOut(BaseModel):
    incident: IncidentOut
    alert_id: UUID
    alert_occurrences: int
    deduplicated: bool


@router.post("", response_model=IncidentOut, status_code=status.HTTP_201_CREATED)
async def create_incident(
    payload: IncidentCreate,
    response: Response,
    session: DatabaseSession,
) -> Incident:
    existing = await session.scalar(
        select(Incident).where(Incident.dedup_key == payload.dedup_key)
    )
    if existing:
        response.status_code = status.HTTP_200_OK
        return existing
    incident = Incident(**payload.model_dump())
    session.add(incident)
    await session.flush()
    session.add(
        AuditEvent(
            incident_id=incident.id,
            action="incident.created",
            details={"status": incident.status, "source": "api"},
        )
    )
    await session.commit()
    await session.refresh(incident)
    return incident


@router.get("", response_model=list[IncidentOut])
async def list_incidents(
    session: DatabaseSession,
    limit: int = 50,
    offset: int = 0,
) -> list[Incident]:
    if not 1 <= limit <= 200 or offset < 0:
        raise HTTPException(
            status_code=422, detail="limit must be 1..200 and offset >= 0"
        )
    result = await session.scalars(
        select(Incident)
        .order_by(Incident.created_at.desc())
        .limit(limit)
        .offset(offset)
    )
    return list(result)


@router.get("/{incident_id}", response_model=IncidentOut)
async def get_incident(incident_id: UUID, session: DatabaseSession) -> Incident:
    incident = await session.get(Incident, incident_id)
    if not incident:
        raise HTTPException(status_code=404, detail="Incident not found")
    return incident


@router.post("/{incident_id}/transitions", response_model=IncidentOut)
async def transition_incident(
    incident_id: UUID,
    payload: IncidentTransition,
    session: DatabaseSession,
) -> Incident:
    incident = await session.get(Incident, incident_id)
    if not incident:
        raise HTTPException(status_code=404, detail="Incident not found")
    current = IncidentStatus(incident.status)
    if payload.status not in INCIDENT_TRANSITIONS[current]:
        raise HTTPException(
            status_code=409,
            detail=(
                f"Invalid incident transition: "
                f"{current.value} -> {payload.status.value}"
            ),
        )
    previous = incident.status
    incident.status = payload.status.value
    incident.resolved_at = (
        datetime.now(UTC)
        if payload.status == IncidentStatus.RESOLVED
        else None
        if payload.status == IncidentStatus.OPEN
        else incident.resolved_at
    )
    session.add(
        AuditEvent(
            incident_id=incident.id,
            action="incident.status_changed",
            actor=payload.actor,
            details={
                "from": previous,
                "to": incident.status,
                "rationale": payload.rationale,
            },
        )
    )
    await session.commit()
    await session.refresh(incident)
    return incident


@router.post("/alerts", response_model=AlertIngestOut)
async def ingest_alert(
    payload: AlertIngest,
    response: Response,
    session: DatabaseSession,
) -> AlertIngestOut:
    now = datetime.now(UTC)
    existing_alert = await session.scalar(
        select(Alert).where(Alert.fingerprint == payload.fingerprint)
    )
    if existing_alert:
        existing_alert.occurrence_count += 1
        existing_alert.last_received_at = now
        incident = await session.get(Incident, existing_alert.incident_id)
        response.status_code = status.HTTP_200_OK
        await session.commit()
        await session.refresh(incident)
        return AlertIngestOut(
            incident=IncidentOut.model_validate(incident),
            alert_id=existing_alert.id,
            alert_occurrences=existing_alert.occurrence_count,
            deduplicated=True,
        )

    incident = await session.scalar(
        select(Incident).where(Incident.dedup_key == payload.dedup_key)
    )
    if incident is None:
        incident = Incident(
            dedup_key=payload.dedup_key,
            title=payload.title,
            description=payload.description,
            service=payload.service,
            environment=payload.environment,
            severity=payload.severity,
        )
        session.add(incident)
        await session.flush()
        session.add(
            AuditEvent(
                incident_id=incident.id,
                action="incident.created",
                details={"status": incident.status, "source": "alert"},
            )
        )
    alert = Alert(
        incident_id=incident.id,
        fingerprint=payload.fingerprint,
        labels=payload.labels,
        annotations=payload.annotations,
        first_received_at=now,
        last_received_at=now,
    )
    session.add(alert)
    session.add(
        AuditEvent(
            incident_id=incident.id,
            action="alert.received",
            details={"fingerprint": payload.fingerprint},
        )
    )
    await session.commit()
    await session.refresh(incident)
    await session.refresh(alert)
    return AlertIngestOut(
        incident=IncidentOut.model_validate(incident),
        alert_id=alert.id,
        alert_occurrences=alert.occurrence_count,
        deduplicated=False,
    )
