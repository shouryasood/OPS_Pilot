"""MCP tool contracts, stdio discovery, reconnect, and safe output bounds."""

import asyncio
from types import SimpleNamespace

import pytest
from pydantic import ValidationError

from app.config import Settings
from app.investigation import InvestigationError, validate_tool_input
from mcp_servers.client_manager import SERVER_MODULES, TOOL_ROUTES, MCPToolManager
from mcp_servers.deployment import server as deployment_server
from mcp_servers.kubernetes import server as kubernetes_server
from mcp_servers.observability import server as observability_server
from mcp_servers.policy import bounded_object


def test_tool_route_contract_has_no_write_tools() -> None:
    assert set(TOOL_ROUTES) == {
        "get_pod_status",
        "get_deployment_status",
        "get_namespace_events",
        "get_container_logs",
        "get_node_health",
        "query_metrics",
        "search_logs",
        "active_alerts",
        "workflow_history",
        "release_metadata",
        "commit_metadata",
    }
    assert all("delete" not in name and "apply" not in name for name in TOOL_ROUTES)


def test_namespace_time_and_query_inputs_are_bounded() -> None:
    assert (
        validate_tool_input(
            "get_pod_status", {"namespace": "demo-app", "pod_name": "payment-1"}
        ).namespace
        == "demo-app"
    )
    with pytest.raises(ValidationError, match="outside the MCP allowlist"):
        validate_tool_input(
            "get_pod_status", {"namespace": "kube-system", "pod_name": "secret-pod"}
        )
    with pytest.raises(ValidationError):
        validate_tool_input(
            "search_logs", {"namespace": "demo-app", "lookback_minutes": 61}
        )
    with pytest.raises(ValidationError):
        validate_tool_input("query_metrics", {"signal": "up", "query": "up"})
    with pytest.raises(InvestigationError, match="not allowed"):
        validate_tool_input("run_shell", {"command": "kubectl get secret"})


def test_mcp_output_is_redacted_and_byte_limited() -> None:
    assert bounded_object({"authorization": "Bearer x"}) == {
        "authorization": "[REDACTED]"
    }
    with pytest.raises(ValueError, match="byte limit"):
        bounded_object({"data": "x" * 100}, max_bytes=32)


def test_tool_audit_record_is_single_and_updated_with_evidence() -> None:
    async def run() -> None:
        manager = MCPToolManager(Settings(_env_file=None))

        class ResultSession:
            async def call_tool(self, _name, _arguments):
                return SimpleNamespace(
                    isError=False,
                    structuredContent={"firing_alerts": []},
                    content=[],
                )

        manager.sessions["observability"] = ResultSession()
        manager.audit_calls.append(
            {"tool_name": "active_alerts", "status": "requested", "evidence_id": None}
        )
        result = await manager.execute("active_alerts", {})
        assert len(manager.audit_calls) == 1
        assert manager.audit_calls[0]["server"] == "observability"
        assert manager.audit_calls[0]["status"] == "succeeded"
        assert manager.audit_calls[0]["evidence_id"] == result["evidence_id"]

    asyncio.run(run())


def test_kubernetes_child_gets_cluster_endpoint_without_provider_secrets(monkeypatch):
    manager = MCPToolManager(Settings(_env_file=None))
    monkeypatch.setenv("KUBERNETES_SERVICE_HOST", "10.96.0.1")
    monkeypatch.setenv("KUBERNETES_SERVICE_PORT", "443")
    monkeypatch.setenv("OPSPILOT_BACKEND_META_API_KEY", "do-not-forward")
    child_env = manager._environment("kubernetes")
    assert child_env["KUBERNETES_SERVICE_HOST"] == "10.96.0.1"
    assert child_env["KUBERNETES_SERVICE_PORT"] == "443"
    assert "OPSPILOT_BACKEND_META_API_KEY" not in child_env


def test_kubernetes_asyncio_incluster_loader_is_called_synchronously(monkeypatch):
    called = []

    class DummyApiClient:
        pass

    monkeypatch.setattr(
        kubernetes_server.config,
        "load_incluster_config",
        lambda: called.append("incluster"),
    )
    monkeypatch.setattr(
        kubernetes_server.config,
        "load_kube_config",
        lambda **_kwargs: pytest.fail("local kubeconfig should not be used"),
    )
    monkeypatch.setattr(
        kubernetes_server.client, "ApiClient", lambda: DummyApiClient()
    )

    async def run():
        assert isinstance(await kubernetes_server._api_client(), DummyApiClient)

    asyncio.run(run())
    assert called == ["incluster"]


def test_observability_tools_use_bounded_queries_and_mocked_responses(monkeypatch):
    requests = []

    class Response:
        def raise_for_status(self):
            return None

        def json(self):
            return {
                "status": "success",
                "data": {
                    "result": [
                        {
                            "metric": {"service": "payment-service"},
                            "values": [["1", "2"]] * 80,
                        }
                    ]
                },
            }

    class Client:
        def __init__(self, **_kwargs):
            pass

        async def __aenter__(self):
            return self

        async def __aexit__(self, *_args):
            return None

        async def get(self, url, params):
            requests.append((url, params))
            return Response()

    monkeypatch.setattr(observability_server.httpx, "AsyncClient", Client)

    async def run():
        tool = observability_server.server._tool_manager._tools["query_metrics"]
        result = await tool.fn("request_rate", 15, 30)
        assert result["source"] == "prometheus"
        assert len(result["series"]) == 1
        assert len(result["series"][0]["values"]) <= 30
        assert requests[0][0].endswith("/api/v1/query_range")
        assert "query" in requests[0][1]
        with pytest.raises(ValueError, match="not allowlisted"):
            await tool.fn("up", 15, 30)
        with pytest.raises(ValueError, match="60"):
            await tool.fn("request_rate", 61, 30)

    asyncio.run(run())


def test_loki_tool_scopes_namespace_and_caps_results(monkeypatch):
    requests = []

    class Response:
        def raise_for_status(self):
            return None

        def json(self):
            return {
                "data": {
                    "result": [
                        {
                            "stream": {"namespace": "demo-app"},
                            "values": [[str(index), "{}"] for index in range(40)],
                        }
                    ]
                }
            }

    class Client:
        def __init__(self, **_kwargs):
            pass

        async def __aenter__(self):
            return self

        async def __aexit__(self, *_args):
            return None

        async def get(self, url, params):
            requests.append((url, params))
            return Response()

    monkeypatch.setattr(observability_server.httpx, "AsyncClient", Client)

    async def run():
        tool = observability_server.server._tool_manager._tools["search_logs"]
        result = await tool.fn("demo-app", 10, 3, "timeout")
        assert result["source"] == "loki"
        assert len(result["streams"][0]["values"]) == 3
        url, params = requests[0]
        assert url.endswith("/loki/api/v1/query_range")
        assert 'namespace="demo-app"' in params["query"]
        assert params["limit"] == "3"
        with pytest.raises(ValueError, match="allowlist"):
            await tool.fn("kube-system", 10, 3, "")

    asyncio.run(run())


def test_github_metadata_is_limited_to_configured_repository(monkeypatch):
    calls = []

    async def fake_get(path, params=None):
        calls.append((path, params))
        return {
            "workflow_runs": [
                {
                    "id": 7,
                    "name": "CI",
                    "status": "completed",
                    "conclusion": "success",
                    "head_branch": "main",
                    "event": "push",
                    "html_url": "https://github.com/example/repo/actions/runs/7",
                }
            ]
        }

    monkeypatch.setattr(deployment_server, "OWNER", "example")
    monkeypatch.setattr(deployment_server, "REPOSITORY", "repo")
    monkeypatch.setattr(deployment_server, "_get", fake_get)

    async def run():
        tool = deployment_server.server._tool_manager._tools["workflow_history"]
        result = await tool.fn(limit=5)
        assert result["repository"] == "example/repo"
        assert len(result["runs"]) == 1
        assert calls == [("/repos/example/repo/actions/runs", {"per_page": 5})]
        with pytest.raises(ValueError, match="1 through 20"):
            await tool.fn(limit=21)

    asyncio.run(run())


def test_stdio_servers_register_and_reconnect_after_transport_loss() -> None:
    async def run() -> None:
        manager = MCPToolManager(Settings(_env_file=None))
        async with manager:
            assert set(await manager.health_check()) == set(SERVER_MODULES)
            server_tools = {
                name: {tool.name for tool in (await session.list_tools()).tools}
                for name, session in manager.sessions.items()
            }
            assert "pod_status" in server_tools["kubernetes"]
            assert {
                "pod_status",
                "deployment_status",
                "namespace_events",
                "container_logs",
                "node_health",
            } == server_tools["kubernetes"]
            assert {"query_metrics", "search_logs", "active_alerts"} <= server_tools[
                "observability"
            ]
            assert {
                "workflow_history",
                "release_metadata",
                "commit_metadata",
            } <= server_tools["deployment"]

            class BrokenSession:
                async def list_tools(self):
                    raise RuntimeError("simulated transport loss")

            manager.sessions["observability"] = BrokenSession()
            state = await manager.health_check()
            assert state["observability"] is True
            assert "observability" in manager.sessions

    asyncio.run(run())
