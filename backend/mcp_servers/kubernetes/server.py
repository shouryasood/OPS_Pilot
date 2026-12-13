"""Kubernetes diagnostics using the read-only in-cluster identity."""

import asyncio
import logging
import os
import sys

from kubernetes_asyncio import client, config
from kubernetes_asyncio.config.config_exception import ConfigException
from mcp.server.fastmcp import FastMCP

from mcp_servers.policy import validate_namespace, validate_resource_name

logging.basicConfig(stream=sys.stderr, level=logging.INFO)
server = FastMCP("OpsPilot Kubernetes diagnostics")
CALL_TIMEOUT = 5.0


async def _api_client() -> client.ApiClient:
    try:
        config.load_incluster_config()
    except ConfigException:
        await config.load_kube_config(context=os.getenv("KUBERNETES_CONTEXT"))
    return client.ApiClient()


def _condition(conditions, name: str) -> str | None:
    return next((item.status for item in (conditions or []) if item.type == name), None)


@server.tool()
async def pod_status(namespace: str, pod_name: str) -> dict:
    """Return bounded readiness and container status for one allowlisted pod."""
    namespace = validate_namespace(namespace)
    pod_name = validate_resource_name(pod_name)
    async with await _api_client() as api:
        pod = await asyncio.wait_for(
            client.CoreV1Api(api).read_namespaced_pod(pod_name, namespace),
            timeout=CALL_TIMEOUT,
        )
    statuses = pod.status.container_statuses or []
    return {
        "namespace": namespace,
        "pod_name": pod.metadata.name,
        "phase": pod.status.phase,
        "ready": all(item.ready for item in statuses) if statuses else False,
        "containers": [
            {
                "name": item.name,
                "ready": item.ready,
                "restarts": item.restart_count,
                "waiting_reason": getattr(
                    getattr(item.state, "waiting", None), "reason", None
                ),
            }
            for item in statuses[:20]
        ],
    }


@server.tool()
async def deployment_status(namespace: str, deployment_name: str) -> dict:
    """Return replica readiness for one allowlisted deployment."""
    namespace = validate_namespace(namespace)
    deployment_name = validate_resource_name(deployment_name)
    async with await _api_client() as api:
        deployment = await asyncio.wait_for(
            client.AppsV1Api(api).read_namespaced_deployment(
                deployment_name, namespace
            ),
            timeout=CALL_TIMEOUT,
        )
    status = deployment.status
    return {
        "namespace": namespace,
        "deployment": deployment.metadata.name,
        "desired": deployment.spec.replicas or 0,
        "ready": status.ready_replicas or 0,
        "available": status.available_replicas or 0,
        "updated": status.updated_replicas or 0,
        "observed_generation": status.observed_generation,
    }


@server.tool()
async def namespace_events(namespace: str, limit: int = 30) -> dict:
    """Return recent events from an allowlisted namespace, capped at 100."""
    namespace = validate_namespace(namespace)
    if not 1 <= limit <= 100:
        raise ValueError("limit must be from 1 through 100")
    async with await _api_client() as api:
        result = await asyncio.wait_for(
            client.CoreV1Api(api).list_namespaced_event(namespace, limit=limit),
            timeout=CALL_TIMEOUT,
        )
    items = sorted(
        result.items,
        key=lambda item: str(
            item.last_timestamp
            or item.event_time
            or item.metadata.creation_timestamp
            or ""
        ),
        reverse=True,
    )
    return {
        "namespace": namespace,
        "events": [
            {
                "type": item.type,
                "reason": item.reason,
                "message": (item.message or "")[:1000],
                "object": item.involved_object.name if item.involved_object else None,
                "count": item.count,
                "last_timestamp": str(item.last_timestamp or item.event_time or ""),
            }
            for item in items[:limit]
        ],
    }


@server.tool()
async def container_logs(
    namespace: str, pod_name: str, container_name: str = "", tail_lines: int = 100
) -> dict:
    """Read a bounded tail of one container's logs in an allowlisted namespace."""
    namespace = validate_namespace(namespace)
    pod_name = validate_resource_name(pod_name)
    if container_name:
        container_name = validate_resource_name(container_name)
    if not 1 <= tail_lines <= 200:
        raise ValueError("tail_lines must be from 1 through 200")
    async with await _api_client() as api:
        text = await asyncio.wait_for(
            client.CoreV1Api(api).read_namespaced_pod_log(
                pod_name,
                namespace,
                container=container_name or None,
                tail_lines=tail_lines,
                limit_bytes=24000,
                timestamps=True,
            ),
            timeout=CALL_TIMEOUT,
        )
    return {
        "namespace": namespace,
        "pod_name": pod_name,
        "container": container_name or None,
        "logs": text[-24000:],
    }


@server.tool()
async def node_health() -> dict:
    """Return readiness and pressure conditions for cluster nodes."""
    async with await _api_client() as api:
        result = await asyncio.wait_for(
            client.CoreV1Api(api).list_node(limit=50), timeout=CALL_TIMEOUT
        )
    return {
        "nodes": [
            {
                "name": item.metadata.name,
                "ready": _condition(item.status.conditions, "Ready"),
                "memory_pressure": _condition(item.status.conditions, "MemoryPressure"),
                "disk_pressure": _condition(item.status.conditions, "DiskPressure"),
                "pid_pressure": _condition(item.status.conditions, "PIDPressure"),
                "unschedulable": bool(item.spec.unschedulable),
            }
            for item in result.items[:50]
        ]
    }


if __name__ == "__main__":
    server.run(transport="stdio")
