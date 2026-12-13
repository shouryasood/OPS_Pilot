"""Prometheus and Loki diagnostics with fixed query templates and strict caps."""

import asyncio
import json
import os
import time

import httpx
from mcp.server.fastmcp import FastMCP

from mcp_servers.policy import validate_namespace

server = FastMCP("OpsPilot observability diagnostics")
PROMETHEUS_URL = os.getenv(
    "OPSPILOT_MCP_PROMETHEUS_URL", "http://localhost:9090"
).rstrip("/")
LOKI_URL = os.getenv("OPSPILOT_MCP_LOKI_URL", "http://localhost:3100").rstrip("/")
HTTP_TIMEOUT = 5.0
MAX_BYTES = 32768
SIGNALS = {
    "http_5xx_rate": (
        'sum(rate(http_requests_total{namespace="demo-app",'
        'service="payment-service",status=~"5.."}[5m]))'
    ),
    "request_rate": (
        'sum(rate(http_requests_total{namespace="demo-app",'
        'service="payment-service"}[5m]))'
    ),
    "request_latency_p95": (
        "histogram_quantile(0.95,sum by (le)("
        'rate(http_request_duration_highr_seconds_bucket{namespace="demo-app",'
        'service="payment-service"}[5m])))'
    ),
    "container_restarts": (
        'max(kube_pod_container_status_restarts_total{namespace="demo-app",'
        'container="payment-service"})'
    ),
    "payment_up": 'up{namespace="demo-app",service="payment-service"}',
}


def _bounded(payload: dict) -> dict:
    encoded = json.dumps(payload, separators=(",", ":"))
    if len(encoded.encode("utf-8")) > MAX_BYTES:
        raise ValueError("observability result exceeds byte limit")
    return payload


@server.tool()
async def query_metrics(
    signal: str, range_minutes: int = 15, step_seconds: int = 30
) -> dict:
    """Query an allowlisted signal over a bounded range; cap returned series."""
    if signal not in SIGNALS:
        raise ValueError("signal is not allowlisted")
    if not 1 <= range_minutes <= 60:
        raise ValueError("range_minutes must be from 1 through 60")
    if not 15 <= step_seconds <= 120:
        raise ValueError("step_seconds must be from 15 through 120")
    now = time.time()
    params = {
        "query": SIGNALS[signal],
        "start": str(now - range_minutes * 60),
        "end": str(now),
        "step": str(step_seconds),
    }
    async with httpx.AsyncClient(timeout=HTTP_TIMEOUT, follow_redirects=False) as http:
        response = await asyncio.wait_for(
            http.get(f"{PROMETHEUS_URL}/api/v1/query_range", params=params),
            HTTP_TIMEOUT + 1,
        )
        response.raise_for_status()
    data = response.json()
    if data.get("status") != "success":
        raise ValueError("Prometheus query did not succeed")
    result = data.get("data", {}).get("result", [])[:20]
    for series in result:
        series["values"] = series.get("values", [])[:30]
    return _bounded(
        {
            "source": "prometheus",
            "signal": signal,
            "range_minutes": range_minutes,
            "step_seconds": step_seconds,
            "series": result,
        }
    )


@server.tool()
async def search_logs(
    namespace: str,
    lookback_minutes: int = 15,
    max_lines: int = 50,
    search_term: str = "",
) -> dict:
    """Search JSON logs in an allowlisted namespace and bounded time window."""
    namespace = validate_namespace(namespace)
    if not 1 <= lookback_minutes <= 60:
        raise ValueError("lookback_minutes must be from 1 through 60")
    if not 1 <= max_lines <= 100:
        raise ValueError("max_lines must be from 1 through 100")
    if len(search_term) > 200 or any(char in search_term for char in "\r\n"):
        raise ValueError("search_term is too long or contains line breaks")
    query = f"{{namespace={json.dumps(namespace)}}} | json"
    if search_term:
        query += f" |= {json.dumps(search_term)}"
    now = time.time_ns()
    params = {
        "query": query,
        "start": str(now - lookback_minutes * 60 * 1_000_000_000),
        "end": str(now),
        "limit": str(max_lines),
        "direction": "backward",
    }
    async with httpx.AsyncClient(timeout=HTTP_TIMEOUT, follow_redirects=False) as http:
        response = await asyncio.wait_for(
            http.get(f"{LOKI_URL}/loki/api/v1/query_range", params=params),
            HTTP_TIMEOUT + 1,
        )
        response.raise_for_status()
    data = response.json()
    streams = []
    for stream in data.get("data", {}).get("result", [])[:10]:
        streams.append(
            {
                "stream": stream.get("stream", {}),
                "values": stream.get("values", [])[: min(max_lines, 30)],
            }
        )
    return _bounded(
        {
            "source": "loki",
            "namespace": namespace,
            "lookback_minutes": lookback_minutes,
            "streams": streams,
        }
    )


@server.tool()
async def active_alerts(limit: int = 50) -> dict:
    """Return currently firing Prometheus alerts, capped at 100."""
    if not 1 <= limit <= 100:
        raise ValueError("limit must be from 1 through 100")
    async with httpx.AsyncClient(timeout=HTTP_TIMEOUT, follow_redirects=False) as http:
        response = await asyncio.wait_for(
            http.get(f"{PROMETHEUS_URL}/api/v1/alerts"), HTTP_TIMEOUT + 1
        )
        response.raise_for_status()
    data = response.json()
    alerts = data.get("data", {}).get("alerts", [])
    firing = [
        {
            "name": alert.get("labels", {}).get("alertname"),
            "state": alert.get("state"),
            "labels": alert.get("labels", {}),
            "annotations": alert.get("annotations", {}),
        }
        for alert in alerts
        if alert.get("state") == "firing"
    ][: min(limit, 25)]
    return _bounded({"source": "prometheus", "firing_alerts": firing})


if __name__ == "__main__":
    server.run(transport="stdio")
