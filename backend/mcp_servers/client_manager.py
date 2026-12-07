"""Bounded subprocess client lifecycle, authorization, and output validation."""

import asyncio
import json
import os
import sys
from contextlib import AsyncExitStack
from pathlib import Path
from uuid import uuid4

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

from app.config import Settings
from mcp_servers.policy import ALLOWED_NAMESPACES, bounded_object

SERVER_MODULES = {
    "kubernetes": "mcp_servers.kubernetes.server",
    "observability": "mcp_servers.observability.server",
    "deployment": "mcp_servers.deployment.server",
}
TOOL_ROUTES = {
    "get_pod_status": ("kubernetes", "pod_status"),
    "get_deployment_status": ("kubernetes", "deployment_status"),
    "get_namespace_events": ("kubernetes", "namespace_events"),
    "get_container_logs": ("kubernetes", "container_logs"),
    "get_node_health": ("kubernetes", "node_health"),
    "query_metrics": ("observability", "query_metrics"),
    "search_logs": ("observability", "search_logs"),
    "active_alerts": ("observability", "active_alerts"),
    "workflow_history": ("deployment", "workflow_history"),
    "release_metadata": ("deployment", "release_metadata"),
    "commit_metadata": ("deployment", "commit_metadata"),
}


class MCPToolError(ValueError):
    """Safe error raised for unavailable or invalid MCP responses."""


class MCPToolManager:
    def __init__(self, settings: Settings):
        self.settings = settings
        self.sessions: dict[str, ClientSession] = {}
        self.stacks: dict[str, AsyncExitStack] = {}
        self.stack_history: list[AsyncExitStack] = []
        self.audit_calls: list[dict] = []
        self._started = False

    async def __aenter__(self):
        try:
            for name in SERVER_MODULES:
                await self._connect(name)
        except Exception:
            await self.aclose()
            raise
        self._started = True
        return self

    async def __aexit__(self, exc_type, exc, traceback):
        await self.aclose()

    def _environment(self, name: str) -> dict[str, str]:
        env = {"PYTHONUNBUFFERED": "1"}
        if name == "kubernetes":
            context = os.getenv("KUBERNETES_CONTEXT")
            kubeconfig = os.getenv("KUBECONFIG")
            service_host = os.getenv("KUBERNETES_SERVICE_HOST")
            service_port = os.getenv("KUBERNETES_SERVICE_PORT")
            if context:
                env["KUBERNETES_CONTEXT"] = context
            if kubeconfig:
                env["KUBECONFIG"] = kubeconfig
            if service_host:
                env["KUBERNETES_SERVICE_HOST"] = service_host
            if service_port:
                env["KUBERNETES_SERVICE_PORT"] = service_port
            return env
        if name == "observability":
            env.update(
                {
                    "OPSPILOT_MCP_PROMETHEUS_URL": self.settings.prometheus_url,
                    "OPSPILOT_MCP_LOKI_URL": self.settings.loki_url,
                }
            )
            return env
        env.update(
            {
                "OPSPILOT_MCP_GITHUB_OWNER": self.settings.mcp_github_owner,
                "OPSPILOT_MCP_GITHUB_REPOSITORY": self.settings.mcp_github_repository,
                "OPSPILOT_MCP_GITHUB_API": self.settings.mcp_github_api,
            }
        )
        if self.settings.mcp_github_token:
            env["OPSPILOT_MCP_GITHUB_TOKEN"] = self.settings.mcp_github_token
        return env

    async def _connect(self, name: str) -> None:
        stack = AsyncExitStack()
        await stack.__aenter__()
        try:
            params = StdioServerParameters(
                command=sys.executable,
                args=["-m", SERVER_MODULES[name]],
                cwd=str(Path(__file__).resolve().parents[1]),
                env=self._environment(name),
            )
            read_stream, write_stream = await asyncio.wait_for(
                stack.enter_async_context(stdio_client(params)),
                timeout=self.settings.mcp_server_start_timeout_seconds,
            )
            session = await asyncio.wait_for(
                stack.enter_async_context(ClientSession(read_stream, write_stream)),
                timeout=self.settings.mcp_server_start_timeout_seconds,
            )
            await asyncio.wait_for(
                session.initialize(),
                timeout=self.settings.mcp_server_start_timeout_seconds,
            )
            listed = await asyncio.wait_for(
                session.list_tools(),
                timeout=self.settings.mcp_server_start_timeout_seconds,
            )
            if not listed.tools:
                raise MCPToolError("MCP server registered no tools")
        except Exception:
            await stack.aclose()
            raise
        # Keep replaced transports alive until shutdown so AnyIO stdio cancel
        # scopes are always exited in reverse entry order.
        self.stacks[name] = stack
        self.stack_history.append(stack)
        self.sessions[name] = session

    async def aclose(self) -> None:
        self.sessions.clear()
        self.stacks.clear()
        while self.stack_history:
            await self.stack_history.pop().aclose()
        self._started = False

    async def health_check(self) -> dict[str, bool]:
        state: dict[str, bool] = {}
        for name in SERVER_MODULES:
            try:
                if name not in self.sessions:
                    await self._connect(name)
                await asyncio.wait_for(
                    self.sessions[name].list_tools(),
                    timeout=self.settings.mcp_tool_timeout_seconds,
                )
                state[name] = True
            except Exception:
                await self._connect(name)
                state[name] = True
        return state

    async def execute(self, tool_name: str, raw_input: object) -> dict:
        if tool_name not in TOOL_ROUTES:
            raise MCPToolError("MCP tool is not authorized")
        from app.investigation import validate_tool_input

        validated = validate_tool_input(tool_name, raw_input, ALLOWED_NAMESPACES)
        server_name, remote_name = TOOL_ROUTES[tool_name]
        arguments = validated.model_dump(exclude_none=True)
        call_record = next(
            (
                item
                for item in reversed(self.audit_calls)
                if item.get("tool_name") == tool_name
                and item.get("status") == "requested"
                and "server" not in item
            ),
            None,
        )
        if call_record is None:
            call_record = {
                "tool_name": tool_name,
                "status": "requested",
                "evidence_id": None,
            }
            self.audit_calls.append(call_record)
        call_record["server"] = server_name
        try:
            result = await asyncio.wait_for(
                self.sessions[server_name].call_tool(remote_name, arguments),
                timeout=self.settings.mcp_tool_timeout_seconds,
            )
        except Exception:
            # A failed transport gets one reconnect; only read-only tools are retried.
            try:
                await self._connect(server_name)
                result = await asyncio.wait_for(
                    self.sessions[server_name].call_tool(remote_name, arguments),
                    timeout=self.settings.mcp_tool_timeout_seconds,
                )
            except Exception as exc:
                call_record["status"] = "unavailable"
                raise MCPToolError("MCP server is unavailable") from exc
        if result.isError:
            call_record["status"] = "tool_error"
            raise MCPToolError("MCP server reported a tool error")
        payload = getattr(result, "structuredContent", None) or getattr(
            result, "structured_content", None
        )
        if payload is None:
            text_blocks = [getattr(block, "text", "") for block in result.content]
            try:
                payload = json.loads("\n".join(text_blocks))
            except (TypeError, ValueError) as exc:
                call_record["status"] = "invalid_output"
                raise MCPToolError("MCP server returned invalid JSON") from exc
        try:
            safe = bounded_object(payload, self.settings.mcp_max_result_bytes)
        except ValueError as exc:
            call_record["status"] = "invalid_output"
            raise MCPToolError(
                "MCP server returned unsafe or oversized output"
            ) from exc
        evidence_id = str(uuid4())
        call_record.update({"status": "succeeded", "evidence_id": evidence_id})
        return {
            "evidence_id": evidence_id,
            "kind": tool_name,
            "source": f"mcp:{server_name}",
            "result": safe,
        }
