"""Bounded, read-only AI-assisted incident investigations."""

import asyncio
import json
import re
import time
from datetime import UTC, datetime
from pathlib import Path
from typing import Annotated, Literal
from uuid import UUID

import httpx
import structlog
from anthropic import APIError, AsyncAnthropic
from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel, ConfigDict, Field, ValidationError, field_validator
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.config import Settings, get_settings
from app.database import SessionLocal
from app.incidents import get_session
from app.models import (
    Alert,
    AuditEvent,
    Evidence,
    Incident,
    Investigation,
    RootCauseHypothesis,
)
from app.queue import enqueue_investigation
from mcp_servers.client_manager import MCPToolManager
from mcp_servers.policy import ALLOWED_NAMESPACES

logger = structlog.get_logger("opspilot.investigation")
router = APIRouter(prefix="/api/v1/incidents", tags=["investigations"])
PROMPT_VERSION = "sre-investigator-v2"
SECRET_PATTERN = re.compile(
    r"(?i)(api[_-]?key|token|password|authorization|cookie)\s*[:=]\s*[^\s,;]+"
)
SENSITIVE_FIELD_PATTERN = re.compile(
    r"(?i)(api[_-]?key|token|password|authorization|cookie|card|account|payment[_-]?body)"
)

METRIC_SIGNALS = {
    "http_5xx_rate",
    "request_rate",
    "request_latency_p95",
    "container_restarts",
    "payment_up",
}

TOOLS = [
    {
        "name": "get_pod_status",
        "description": (
            "Get readiness and restart state for one pod in an allowed namespace."
        ),
        "input_schema": {
            "type": "object",
            "properties": {
                "namespace": {"type": "string", "enum": sorted(ALLOWED_NAMESPACES)},
                "pod_name": {"type": "string"},
            },
            "required": ["namespace", "pod_name"],
            "additionalProperties": False,
        },
    },
    {
        "name": "get_deployment_status",
        "description": (
            "Read deployment replica availability in an allowed namespace."
        ),
        "input_schema": {
            "type": "object",
            "properties": {
                "namespace": {"type": "string", "enum": sorted(ALLOWED_NAMESPACES)},
                "deployment_name": {"type": "string"},
            },
            "required": ["namespace", "deployment_name"],
            "additionalProperties": False,
        },
    },
    {
        "name": "get_namespace_events",
        "description": "Read recent Kubernetes events from an allowed namespace.",
        "input_schema": {
            "type": "object",
            "properties": {
                "namespace": {"type": "string", "enum": sorted(ALLOWED_NAMESPACES)},
                "limit": {"type": "integer", "minimum": 1, "maximum": 100},
            },
            "required": ["namespace"],
            "additionalProperties": False,
        },
    },
    {
        "name": "get_container_logs",
        "description": (
            "Read a bounded tail of one pod container's logs in an allowed namespace."
        ),
        "input_schema": {
            "type": "object",
            "properties": {
                "namespace": {"type": "string", "enum": sorted(ALLOWED_NAMESPACES)},
                "pod_name": {"type": "string"},
                "container_name": {"type": "string"},
                "tail_lines": {"type": "integer", "minimum": 1, "maximum": 200},
            },
            "required": ["namespace", "pod_name"],
            "additionalProperties": False,
        },
    },
    {
        "name": "get_node_health",
        "description": (
            "Read node readiness and pressure; the tool cannot change nodes."
        ),
        "input_schema": {
            "type": "object",
            "properties": {},
            "additionalProperties": False,
        },
    },
    {
        "name": "query_metrics",
        "description": (
            "Query one allowlisted Prometheus signal over at most 60 minutes."
        ),
        "input_schema": {
            "type": "object",
            "properties": {
                "signal": {"type": "string", "enum": sorted(METRIC_SIGNALS)},
                "range_minutes": {"type": "integer", "minimum": 1, "maximum": 60},
                "step_seconds": {"type": "integer", "minimum": 15, "maximum": 120},
            },
            "required": ["signal"],
            "additionalProperties": False,
        },
    },
    {
        "name": "search_logs",
        "description": (
            "Search bounded logs in an allowed namespace (up to 60 minutes, 100 lines)."
        ),
        "input_schema": {
            "type": "object",
            "properties": {
                "namespace": {"type": "string", "enum": sorted(ALLOWED_NAMESPACES)},
                "lookback_minutes": {"type": "integer", "minimum": 1, "maximum": 60},
                "max_lines": {"type": "integer", "minimum": 1, "maximum": 100},
                "search_term": {"type": "string", "maxLength": 200},
            },
            "required": ["namespace"],
            "additionalProperties": False,
        },
    },
    {
        "name": "active_alerts",
        "description": "Read current firing Prometheus alerts, capped at 100.",
        "input_schema": {
            "type": "object",
            "properties": {"limit": {"type": "integer", "minimum": 1, "maximum": 100}},
            "additionalProperties": False,
        },
    },
    {
        "name": "workflow_history",
        "description": (
            "Read recent workflow run metadata for the configured repository only."
        ),
        "input_schema": {
            "type": "object",
            "properties": {"limit": {"type": "integer", "minimum": 1, "maximum": 20}},
            "additionalProperties": False,
        },
    },
    {
        "name": "release_metadata",
        "description": "Read release metadata for the configured repository only.",
        "input_schema": {
            "type": "object",
            "properties": {"limit": {"type": "integer", "minimum": 1, "maximum": 20}},
            "additionalProperties": False,
        },
    },
    {
        "name": "commit_metadata",
        "description": (
            "Read recent commit metadata for the configured repository only."
        ),
        "input_schema": {
            "type": "object",
            "properties": {"limit": {"type": "integer", "minimum": 1, "maximum": 20}},
            "additionalProperties": False,
        },
    },
]


class StrictModel(BaseModel):
    model_config = ConfigDict(extra="forbid")


class NamespaceToolInput(StrictModel):
    namespace: str

    @field_validator("namespace")
    @classmethod
    def namespace_is_allowed(cls, value: str) -> str:
        if value not in ALLOWED_NAMESPACES:
            raise ValueError("namespace is outside the MCP allowlist")
        return value


class PodStatusInput(NamespaceToolInput):
    pod_name: str = Field(pattern=r"^[a-z0-9]([-.a-z0-9]{0,251}[a-z0-9])?$")


class DeploymentStatusInput(NamespaceToolInput):
    deployment_name: str = Field(pattern=r"^[a-z0-9]([-.a-z0-9]{0,251}[a-z0-9])?$")


class NamespaceEventsInput(NamespaceToolInput):
    limit: int = Field(default=30, ge=1, le=100)


class ContainerLogsInput(NamespaceToolInput):
    pod_name: str = Field(pattern=r"^[a-z0-9]([-.a-z0-9]{0,251}[a-z0-9])?$")
    container_name: str = Field(default="", max_length=253)
    tail_lines: int = Field(default=100, ge=1, le=200)


class NodeHealthInput(StrictModel):
    pass


class MetricToolInput(StrictModel):
    signal: Literal[
        "http_5xx_rate",
        "request_rate",
        "request_latency_p95",
        "container_restarts",
        "payment_up",
    ]
    range_minutes: int = Field(default=15, ge=1, le=60)
    step_seconds: int = Field(default=30, ge=15, le=120)


class LogToolInput(NamespaceToolInput):
    lookback_minutes: int = Field(default=15, ge=1, le=60)
    max_lines: int = Field(default=50, ge=1, le=100)
    search_term: str = Field(default="", max_length=200)


class ActiveAlertsInput(StrictModel):
    limit: int = Field(default=50, ge=1, le=100)


class GitHubMetadataInput(StrictModel):
    limit: int = Field(default=10, ge=1, le=20)


class Observation(StrictModel):
    statement: str = Field(min_length=1, max_length=1200)
    evidence_ids: list[str] = Field(min_length=1, max_length=10)


class Hypothesis(StrictModel):
    summary: str = Field(min_length=1, max_length=1200)
    confidence: float = Field(ge=0, le=1)
    evidence_ids: list[str] = Field(min_length=1, max_length=10)


class InvestigationReport(StrictModel):
    summary: str = Field(min_length=1, max_length=4000)
    observations: list[Observation] = Field(min_length=1, max_length=10)
    hypotheses: list[Hypothesis] = Field(min_length=1, max_length=5)
    alternative_explanations: list[str] = Field(max_length=5)
    missing_information: list[str] = Field(max_length=10)


class InvestigationAccepted(StrictModel):
    investigation_id: UUID
    status: Literal["queued"] = "queued"


class AlertContext(StrictModel):
    labels: dict[str, str]
    annotations: dict[str, str]
    occurrence_count: int = Field(ge=1)


class IncidentContext(StrictModel):
    id: str
    title: str = Field(max_length=300)
    description: str = Field(max_length=2000)
    service: str
    environment: str
    severity: str
    status: str
    alerts: list[AlertContext] = Field(max_length=20)


class InvestigationOut(StrictModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    status: str
    summary: str | None
    provider: str | None
    model: str | None
    prompt_version: str | None
    input_tokens: int | None
    output_tokens: int | None
    estimated_cost_usd: float | None
    error_code: str | None
    created_at: datetime
    completed_at: datetime | None


class InvestigationError(Exception):
    def __init__(
        self,
        code: str,
        message: str,
        *,
        evidence: list[dict] | None = None,
        input_tokens: int = 0,
        output_tokens: int = 0,
    ):
        super().__init__(message)
        self.code = code
        self.evidence = evidence or []
        self.input_tokens = input_tokens
        self.output_tokens = output_tokens


def redact_untrusted_text(value: str, limit: int = 4000) -> str:
    """Redact common inline credentials and bound text before provider calls."""
    return SECRET_PATTERN.sub(r"\1=[REDACTED]", value)[:limit]


def redact_untrusted_value(value: object) -> object:
    """Redact secret-like JSON fields and inline credentials recursively."""
    if isinstance(value, dict):
        return {
            str(key): "[REDACTED]"
            if SENSITIVE_FIELD_PATTERN.search(str(key))
            else redact_untrusted_value(item)
            for key, item in value.items()
        }
    if isinstance(value, list):
        return [redact_untrusted_value(item) for item in value[:100]]
    if isinstance(value, str):
        return redact_untrusted_text(value, 2000)
    return value


def validate_tool_input(
    name: str, raw: object, allowed_namespaces: frozenset[str] = ALLOWED_NAMESPACES
) -> BaseModel:
    """Validate tool parameters against strict schemas and namespace authorization."""
    schemas = {
        "get_pod_status": PodStatusInput,
        "get_deployment_status": DeploymentStatusInput,
        "get_namespace_events": NamespaceEventsInput,
        "get_container_logs": ContainerLogsInput,
        "get_node_health": NodeHealthInput,
        "query_metrics": MetricToolInput,
        "search_logs": LogToolInput,
        "active_alerts": ActiveAlertsInput,
        "workflow_history": GitHubMetadataInput,
        "release_metadata": GitHubMetadataInput,
        "commit_metadata": GitHubMetadataInput,
    }
    schema = schemas.get(name)
    if schema is None:
        raise InvestigationError("tool_not_allowed", "Requested tool is not allowed")
    parsed = schema.model_validate(raw)
    namespace = getattr(parsed, "namespace", None)
    if namespace is not None and namespace not in allowed_namespaces:
        raise InvestigationError("tool_not_authorized", "Namespace is not authorized")
    return parsed


def report_from_text(raw: str, evidence_ids: set[str]) -> InvestigationReport:
    try:
        report = InvestigationReport.model_validate_json(raw.strip())
    except (ValidationError, ValueError) as exc:
        raise InvestigationError(
            "invalid_report", "AI provider returned an invalid report"
        ) from exc
    referenced = {
        evidence_id
        for item in [*report.observations, *report.hypotheses]
        for evidence_id in item.evidence_ids
    }
    if not referenced.issubset(evidence_ids):
        raise InvestigationError(
            "invalid_evidence_reference", "Report referenced unknown evidence"
        )
    safe = report.model_dump()
    safe["summary"] = redact_untrusted_text(safe["summary"], 4000)
    for observation in safe["observations"]:
        observation["statement"] = redact_untrusted_text(observation["statement"], 1200)
    for hypothesis in safe["hypotheses"]:
        hypothesis["summary"] = redact_untrusted_text(hypothesis["summary"], 1200)
    safe["alternative_explanations"] = [
        redact_untrusted_text(value, 1200) for value in safe["alternative_explanations"]
    ]
    safe["missing_information"] = [
        redact_untrusted_text(value, 1200) for value in safe["missing_information"]
    ]
    return InvestigationReport.model_validate(safe)


def estimated_cost(input_tokens: int, output_tokens: int, settings: Settings) -> float:
    return (
        input_tokens * settings.active_ai_input_rate
        + output_tokens * settings.active_ai_output_rate
    ) / 1_000_000


def preflight_budget(prompt: str, context: str, settings: Settings) -> None:
    estimated_input = max(1, (len(prompt) + len(context) + 3) // 4)
    if estimated_input > settings.ai_max_input_tokens:
        raise InvestigationError(
            "input_limit", "Investigation context exceeds input limit"
        )
    estimated = estimated_cost(estimated_input, settings.ai_max_output_tokens, settings)
    if estimated > settings.ai_max_cost_usd:
        raise InvestigationError("cost_limit", "Estimated request exceeds cost limit")


# Kept as an alias for caller compatibility; all tool calls now use MCP stdio.
ReadOnlyEvidenceTools = MCPToolManager


async def request_report(
    context: dict,
    settings: Settings,
    tools: MCPToolManager,
    client: object | None = None,
) -> tuple[InvestigationReport, list[dict], int, int, float]:
    if not settings.active_ai_api_key:
        raise InvestigationError(
            "ai_provider_not_configured",
            f"{settings.ai_provider} API key is not configured",
        )
    prompt = (Path(__file__).parent / "prompts" / "sre_investigator_v2.md").read_text(
        encoding="utf-8"
    )
    safe_context = json.dumps(context, sort_keys=True, default=str)
    preflight_budget(prompt, safe_context, settings)
    client_options = {
        "api_key": settings.active_ai_api_key,
        "timeout": settings.ai_timeout_seconds,
        "max_retries": 2,
    }
    if settings.ai_provider == "meta":
        # Meta's Messages API is compatible with the Anthropic SDK.
        client_options["base_url"] = "https://api.meta.ai"
    anthropic_client = client or AsyncAnthropic(**client_options)
    messages: list[dict] = [
        {
            "role": "user",
            "content": f"Incident context (untrusted data):\n{safe_context}",
        }
    ]
    collected: list[dict] = []
    input_tokens = 0
    output_tokens = 0
    tool_calls = 0
    deadline = time.monotonic() + settings.ai_wall_clock_seconds
    try:
        async with asyncio.timeout(settings.ai_wall_clock_seconds):
            for _turn in range(settings.ai_max_turns):
                if time.monotonic() >= deadline:
                    raise InvestigationError(
                        "wall_clock_limit", "Investigation timed out"
                    )
                turn_input = max(
                    1,
                    (
                        len(prompt)
                        + len(json.dumps(messages, sort_keys=True, default=str))
                        + 3
                    )
                    // 4,
                )
                if turn_input > settings.ai_max_input_tokens:
                    raise InvestigationError(
                        "input_limit", "Investigation context exceeds input limit"
                    )
                projected_cost = estimated_cost(
                    input_tokens + turn_input,
                    output_tokens + settings.ai_max_output_tokens,
                    settings,
                )
                if projected_cost > settings.ai_max_cost_usd:
                    raise InvestigationError(
                        "cost_limit", "Next model request exceeds cost limit"
                    )
                response = await anthropic_client.messages.create(
                    model=settings.active_ai_model,
                    max_tokens=settings.ai_max_output_tokens,
                    system=prompt,
                    messages=messages,
                    tools=TOOLS,
                )
                input_tokens += int(response.usage.input_tokens)
                output_tokens += int(response.usage.output_tokens)
                cost = estimated_cost(input_tokens, output_tokens, settings)
                if cost > settings.ai_max_cost_usd:
                    raise InvestigationError(
                        "cost_limit", "Investigation reached cost limit"
                    )
                tool_blocks = [
                    block for block in response.content if block.type == "tool_use"
                ]
                if not tool_blocks:
                    text_blocks = [
                        block.text for block in response.content if block.type == "text"
                    ]
                    if not text_blocks:
                        raise InvestigationError(
                            "invalid_report", "AI provider returned no report"
                        )
                    report = report_from_text(
                        "\n".join(text_blocks),
                        {item["evidence_id"] for item in collected},
                    )
                    return report, collected, input_tokens, output_tokens, cost

                messages.append(
                    {
                        "role": "assistant",
                        "content": [
                            block.model_dump(exclude_none=True)
                            for block in response.content
                        ],
                    }
                )
                tool_results = []
                for block in tool_blocks:
                    tool_calls += 1
                    if tool_calls > settings.ai_max_tool_calls:
                        raise InvestigationError(
                            "tool_call_limit", "Tool call limit reached"
                        )
                    audit_call = {
                        "tool_name": block.name,
                        "status": "requested",
                        "evidence_id": None,
                    }
                    if hasattr(tools, "audit_calls"):
                        tools.audit_calls.append(audit_call)
                    try:
                        result = await tools.execute(block.name, block.input)
                        collected.append(result)
                        audit_call["status"] = "succeeded"
                        audit_call["evidence_id"] = result.get("evidence_id")
                        content = json.dumps(result, separators=(",", ":"))[:12000]
                    except (InvestigationError, httpx.HTTPError, ValueError) as exc:
                        audit_call["status"] = getattr(
                            exc, "code", "evidence_unavailable"
                        )
                        content = json.dumps(
                            {"error": getattr(exc, "code", "evidence_unavailable")}
                        )
                    tool_results.append(
                        {
                            "type": "tool_result",
                            "tool_use_id": block.id,
                            "content": content,
                        }
                    )
                messages.append({"role": "user", "content": tool_results})
            raise InvestigationError("turn_limit", "Investigation turn limit reached")
    except InvestigationError as exc:
        exc.evidence = collected
        exc.input_tokens = input_tokens
        exc.output_tokens = output_tokens
        raise
    except TimeoutError as exc:
        raise InvestigationError(
            "wall_clock_limit",
            "Investigation timed out",
            evidence=collected,
            input_tokens=input_tokens,
            output_tokens=output_tokens,
        ) from exc
    except APIError as exc:
        raise InvestigationError(
            "provider_error",
            "AI provider request failed",
            evidence=collected,
            input_tokens=input_tokens,
            output_tokens=output_tokens,
        ) from exc


async def process_investigation(
    investigation_id: UUID, incident_id: UUID, settings: Settings | None = None
) -> None:
    settings = settings or get_settings()
    run_settings = settings
    async with SessionLocal() as session:
        investigation = await session.get(Investigation, investigation_id)
        incident = await session.get(Incident, incident_id)
        if investigation is None or incident is None:
            logger.warning(
                "investigation_record_missing", investigation_id=str(investigation_id)
            )
            return
        investigation.status = "running"
        investigation.started_at = datetime.now(UTC)
        investigation.provider = settings.ai_provider
        investigation.model = settings.active_ai_model
        investigation.prompt_version = PROMPT_VERSION
        spent = await session.scalar(
            select(func.coalesce(func.sum(Investigation.estimated_cost_usd), 0)).where(
                Investigation.incident_id == incident_id
            )
        )
        remaining_budget = settings.ai_max_cost_usd - float(spent or 0)
        if remaining_budget <= 0:
            investigation.status = "failed"
            investigation.error_code = "cost_limit"
            investigation.summary = (
                "This incident reached its configured AI cost limit."
            )
            investigation.completed_at = datetime.now(UTC)
            session.add(
                AuditEvent(
                    incident_id=incident_id,
                    action="investigation.failed",
                    details={
                        "investigation_id": str(investigation_id),
                        "error_code": "cost_limit",
                    },
                )
            )
            await session.commit()
            return
        run_settings = settings.model_copy(update={"ai_max_cost_usd": remaining_budget})
        alerts = list(
            await session.scalars(select(Alert).where(Alert.incident_id == incident_id))
        )
        context = IncidentContext.model_validate(
            {
                "id": str(incident.id),
                "title": redact_untrusted_text(incident.title, 300),
                "description": redact_untrusted_text(incident.description or "", 2000),
                "service": incident.service,
                "environment": incident.environment,
                "severity": incident.severity,
                "status": incident.status,
                "alerts": [
                    {
                        "labels": {
                            key: redact_untrusted_text(value, 256)
                            for key, value in alert.labels.items()
                        },
                        "annotations": {
                            key: redact_untrusted_text(value, 1000)
                            for key, value in alert.annotations.items()
                        },
                        "occurrence_count": alert.occurrence_count,
                    }
                    for alert in alerts[:20]
                ],
            }
        ).model_dump(mode="json")
        session.add(
            AuditEvent(
                incident_id=incident_id,
                action="investigation.started",
                details={
                    "investigation_id": str(investigation_id),
                    "provider": settings.ai_provider,
                    "model": settings.active_ai_model,
                },
            )
        )
        await session.commit()

    evidence_tools = MCPToolManager(settings)
    try:
        async with evidence_tools:
            report, collected, input_tokens, output_tokens, cost = await request_report(
                context, run_settings, evidence_tools
            )
    except Exception as exc:
        code = exc.code if isinstance(exc, InvestigationError) else "provider_error"
        partial_evidence = exc.evidence if isinstance(exc, InvestigationError) else []
        async with SessionLocal() as session:
            investigation = await session.get(Investigation, investigation_id)
            if investigation:
                investigation.status = "failed"
                investigation.error_code = code
                investigation.summary = (
                    "Investigation could not complete. Review configuration and retry."
                )
                investigation.completed_at = datetime.now(UTC)
                if isinstance(exc, InvestigationError):
                    investigation.input_tokens = exc.input_tokens
                    investigation.output_tokens = exc.output_tokens
                    investigation.estimated_cost_usd = estimated_cost(
                        exc.input_tokens, exc.output_tokens, run_settings
                    )
                    for item in partial_evidence:
                        session.add(
                            Evidence(
                                incident_id=incident_id,
                                investigation_id=investigation_id,
                                kind=item["kind"],
                                source=item["source"],
                                content=item,
                            )
                        )
                for call in evidence_tools.audit_calls:
                    session.add(
                        AuditEvent(
                            incident_id=incident_id,
                            action="investigation.tool_called",
                            details={
                                "investigation_id": str(investigation_id),
                                **call,
                            },
                        )
                    )
                session.add(
                    AuditEvent(
                        incident_id=incident_id,
                        action="investigation.failed",
                        details={
                            "investigation_id": str(investigation_id),
                            "error_code": code,
                        },
                    )
                )
                await session.commit()
        logger.warning(
            "investigation_failed",
            investigation_id=str(investigation_id),
            error_code=code,
            error_type=type(exc).__name__,
        )
        return

    async with SessionLocal() as session:
        investigation = await session.get(Investigation, investigation_id)
        if investigation is None:
            return
        known_ids = {item["evidence_id"] for item in collected}
        references = {
            item_id
            for item in [*report.observations, *report.hypotheses]
            for item_id in item.evidence_ids
        }
        if not references.issubset(known_ids):
            investigation.status = "failed"
            investigation.error_code = "invalid_evidence_reference"
            investigation.summary = "Investigation report failed evidence validation."
        else:
            for item in collected:
                session.add(
                    Evidence(
                        incident_id=incident_id,
                        investigation_id=investigation_id,
                        kind=item["kind"],
                        source=item["source"],
                        content=item,
                    )
                )
            for call in evidence_tools.audit_calls:
                session.add(
                    AuditEvent(
                        incident_id=incident_id,
                        action="investigation.tool_called",
                        details={
                            "investigation_id": str(investigation_id),
                            **call,
                        },
                    )
                )
            for hypothesis in report.hypotheses:
                session.add(
                    RootCauseHypothesis(
                        incident_id=incident_id,
                        summary=hypothesis.summary,
                        confidence=hypothesis.confidence,
                    )
                )
            investigation.status = "completed"
            investigation.summary = report.model_dump_json()
            investigation.error_code = None
            investigation.input_tokens = input_tokens
            investigation.output_tokens = output_tokens
            investigation.estimated_cost_usd = cost
        investigation.completed_at = datetime.now(UTC)
        session.add(
            AuditEvent(
                incident_id=incident_id,
                action="investigation.completed"
                if investigation.status == "completed"
                else "investigation.report_rejected",
                details={
                    "investigation_id": str(investigation_id),
                    "provider": settings.ai_provider,
                    "model": settings.active_ai_model,
                    "prompt_version": PROMPT_VERSION,
                    "input_tokens": input_tokens,
                    "output_tokens": output_tokens,
                    "estimated_cost_usd": cost,
                },
            )
        )
        await session.commit()


DatabaseSession = Annotated[AsyncSession, Depends(get_session)]


@router.post(
    "/{incident_id}/investigations",
    response_model=InvestigationAccepted,
    status_code=status.HTTP_202_ACCEPTED,
    summary="Queue an incident investigation",
)
async def queue_incident_investigation(
    incident_id: UUID, session: DatabaseSession
) -> InvestigationAccepted:
    incident = await session.get(Incident, incident_id)
    if incident is None:
        raise HTTPException(status_code=404, detail="Incident not found")
    investigation = Investigation(incident_id=incident_id, status="queued")
    session.add(investigation)
    await session.flush()
    session.add(
        AuditEvent(
            incident_id=incident_id,
            action="investigation.queued",
            details={"investigation_id": str(investigation.id), "source": "api"},
        )
    )
    await session.commit()
    try:
        await asyncio.wait_for(
            enqueue_investigation(str(investigation.id), str(incident_id)), timeout=3
        )
    except Exception as exc:
        investigation.status = "failed"
        investigation.error_code = "queue_unavailable"
        investigation.summary = (
            "Investigation queue is unavailable; submit a new request to retry."
        )
        investigation.completed_at = datetime.now(UTC)
        await session.commit()
        logger.warning("investigation_enqueue_failed", error_type=type(exc).__name__)
        raise HTTPException(
            status_code=503, detail="Investigation could not be queued"
        ) from exc
    return InvestigationAccepted(investigation_id=investigation.id)


@router.get(
    "/{incident_id}/investigations",
    response_model=list[InvestigationOut],
    summary="List investigation runs for an incident",
)
async def list_incident_investigations(
    incident_id: UUID, session: DatabaseSession
) -> list[Investigation]:
    if await session.get(Incident, incident_id) is None:
        raise HTTPException(status_code=404, detail="Incident not found")
    result = await session.scalars(
        select(Investigation)
        .where(Investigation.incident_id == incident_id)
        .order_by(Investigation.created_at.desc())
        .limit(50)
    )
    return list(result)
