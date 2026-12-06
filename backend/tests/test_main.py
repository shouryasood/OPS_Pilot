from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_liveness_and_readiness(monkeypatch) -> None:
    async def ready() -> None:
        return None

    monkeypatch.setattr("app.main.check_database", ready)
    monkeypatch.setattr("app.main.ping_queue", ready)
    assert client.get("/health/live").json() == {"status": "ok"}
    assert client.get("/health/ready").json() == {"status": "ready"}


def test_request_id_is_returned_and_logged(caplog) -> None:
    response = client.get("/health/live", headers={"X-Request-ID": "test-request-123"})
    assert response.headers["X-Request-ID"] == "test-request-123"
    assert '"request_id": "test-request-123"' in caplog.text


def test_missing_route_uses_safe_http_error_response() -> None:
    response = client.get("/missing")
    assert response.status_code == 404
    assert response.json()["detail"] == "Not Found"


def test_local_frontend_origin_is_allowed() -> None:
    response = client.options(
        "/health/live",
        headers={
            "Origin": "http://localhost:5173",
            "Access-Control-Request-Method": "GET",
        },
    )
    assert response.headers["access-control-allow-origin"] == "http://localhost:5173"


def test_openapi_metadata() -> None:
    schema = client.get("/openapi.json").json()
    assert schema["info"]["title"] == "OpsPilot API"
    assert schema["info"]["version"] == "0.1.0"
    assert "/health/live" in schema["paths"]
