import json
import logging
import os
import socket
import time
from uuid import uuid4

from fastapi import FastAPI, HTTPException, Request
from pydantic import BaseModel, Field
from prometheus_fastapi_instrumentator import Instrumentator

app = FastAPI(title="OpsPilot Sample Payment Service")

logger = logging.getLogger("payment_service")
logger.setLevel(logging.INFO)
logger.propagate = False
if not logger.handlers:
    logger.addHandler(logging.StreamHandler())

DEMO_FAILURES_ENABLED = (
    os.getenv("OPSPILOT_DEMO_FAILURES", "false").lower() == "true"
)
DEMO_DB_HOST = os.getenv(
    "OPSPILOT_DEMO_DB_HOST",
    "database-blackhole.failure-scenarios.svc.cluster.local",
)
DEMO_DB_PORT = int(os.getenv("OPSPILOT_DEMO_DB_PORT", "5432"))
DEMO_DB_TIMEOUT_SECONDS = float(
    os.getenv("OPSPILOT_DEMO_DB_TIMEOUT_SECONDS", "0.5")
)


@app.middleware("http")
async def log_request(request, call_next):
    request_id = request.headers.get("x-request-id") or str(uuid4())
    started = time.perf_counter()
    status_code = 500

    try:
        response = await call_next(request)
        status_code = response.status_code
        response.headers["x-request-id"] = request_id
        return response
    finally:
        logger.info(
            json.dumps(
                {
                    "request_id": request_id,
                    "method": request.method,
                    "path": request.url.path,
                    "status_code": status_code,
                    "duration_ms": round(
                        (time.perf_counter() - started) * 1000, 2
                    ),
                },
                separators=(",", ":"),
            )
        )


class PaymentRequest(BaseModel):
    amount: float = Field(gt=0)
    currency: str = Field(pattern=r"^[A-Z]{3}$")


@app.get("/health")
def health():
    return {"status": "ok"}


@app.get("/ready")
def ready():
    return {"status": "ready"}


@app.post("/payments")
def create_payment(payment: PaymentRequest):
    return {
        "payment_id": str(uuid4()),
        "status": "accepted",
        "amount": payment.amount,
        "currency": payment.currency,
    }


if DEMO_FAILURES_ENABLED:

    @app.get("/demo/fail")
    def demo_fail():
        raise HTTPException(
            status_code=500,
            detail="controlled local demo failure",
        )

    @app.get("/demo/slow")
    def demo_slow():
        time.sleep(1.0)
        return {"status": "slow-demo"}

    @app.get("/demo/database-timeout")
    def demo_database_timeout():
        timeout_ms = int(DEMO_DB_TIMEOUT_SECONDS * 1000)
        try:
            with socket.create_connection(
                (DEMO_DB_HOST, DEMO_DB_PORT),
                timeout=DEMO_DB_TIMEOUT_SECONDS,
            ) as connection:
                connection.settimeout(DEMO_DB_TIMEOUT_SECONDS)
                connection.sendall(b"PING\\n")
                response = connection.recv(1)
                if not response:
                    raise socket.timeout("simulated database did not respond")
        except TimeoutError as exc:
            logger.warning(
                json.dumps(
                    {
                        "event": "dependency_timeout",
                        "dependency": "database-blackhole",
                        "timeout_ms": timeout_ms,
                    },
                    separators=(",", ":"),
                )
            )
            raise HTTPException(
                status_code=504,
                detail="simulated database timeout",
            ) from exc
        except OSError as exc:
            logger.warning(
                json.dumps(
                    {
                        "event": "dependency_unavailable",
                        "dependency": "database-blackhole",
                        "error_type": type(exc).__name__,
                    },
                    separators=(",", ":"),
                )
            )
            raise HTTPException(
                status_code=503,
                detail="simulated database unavailable",
            ) from exc

        raise HTTPException(
            status_code=504,
            detail="simulated database timeout",
        )

    @app.post("/demo/alertmanager-webhook")
    async def alertmanager_webhook(request: Request):
        try:
            payload = await request.json()
        except ValueError as exc:
            raise HTTPException(
                status_code=400,
                detail="invalid JSON payload",
            ) from exc
        if not isinstance(payload, dict) or not isinstance(
            payload.get("alerts", []), list
        ):
            raise HTTPException(
                status_code=400,
                detail="invalid Alertmanager payload",
            )
        return {
            "status": "accepted",
            "alerts_received": len(payload.get("alerts", [])),
        }


Instrumentator().instrument(app).expose(
    app, endpoint="/metrics", include_in_schema=False
)

