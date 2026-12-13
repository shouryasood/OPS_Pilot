"""OpsPilot FastAPI application entrypoint."""

import time
from uuid import uuid4

import structlog
from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from sqlalchemy.exc import SQLAlchemyError
from starlette.exceptions import HTTPException as StarletteHTTPException

from app.alertmanager import router as alertmanager_router
from app.config import get_settings
from app.database import check_database
from app.incidents import router as incident_router
from app.investigation import router as investigation_router
from app.logging_config import configure_logging
from app.queue import enqueue_probe, ping_queue

settings = get_settings()
configure_logging(settings.log_level)
logger = structlog.get_logger("opspilot.api")

app = FastAPI(
    title=settings.app_name,
    summary="Incident intake and investigation API for OpsPilot.",
    description=(
        "Backend API for receiving operational alerts and managing incident "
        "investigations. It exposes health endpoints, incident lifecycle APIs, "
        "and a validated Alertmanager webhook that queues investigation tasks."
    ),
    version="0.1.0",
    contact={"name": "OpsPilot maintainers"},
    license_info={"name": "MIT"},
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=False,
    allow_methods=["GET", "POST", "PUT", "PATCH", "DELETE", "OPTIONS"],
    allow_headers=["Authorization", "Content-Type", "X-Request-ID"],
    expose_headers=["X-Request-ID"],
)
app.include_router(incident_router)
app.include_router(alertmanager_router)
app.include_router(investigation_router)
from app.remediation.router import router as remediation_router


app.include_router(remediation_router)


@app.middleware("http")
async def request_context(request: Request, call_next):
    incoming_id = request.headers.get("x-request-id", "").strip()
    request_id = incoming_id if 0 < len(incoming_id) <= 128 else str(uuid4())
    started = time.perf_counter()
    status_code = 500
    request_logger = logger.bind(
        request_id=request_id,
        method=request.method,
        path=request.url.path,
    )
    try:
        response = await call_next(request)
        status_code = response.status_code
        response.headers["X-Request-ID"] = request_id
        return response
    except Exception:
        request_logger.exception("request_unhandled_exception")
        raise
    finally:
        request_logger.info(
            "http_request_complete",
            status_code=status_code,
            duration_ms=round((time.perf_counter() - started) * 1000, 2),
        )


@app.exception_handler(RequestValidationError)
async def validation_exception_handler(
    request: Request, exc: RequestValidationError
) -> JSONResponse:
    request_id = request.headers.get("x-request-id", "")
    logger.info(
        "request_validation_failed",
        request_id=request_id or None,
        path=request.url.path,
        error_count=len(exc.errors()),
    )
    return JSONResponse(
        status_code=422,
        content={
            "detail": "Request validation failed",
            "request_id": request_id or None,
        },
    )


@app.exception_handler(StarletteHTTPException)
async def http_exception_handler(
    request: Request, exc: StarletteHTTPException
) -> JSONResponse:
    request_id = request.headers.get("x-request-id", "")
    return JSONResponse(
        status_code=exc.status_code,
        content={
            "detail": exc.detail,
            "request_id": request_id or None,
        },
        headers=exc.headers,
    )


@app.exception_handler(SQLAlchemyError)
async def database_exception_handler(
    request: Request, exc: SQLAlchemyError
) -> JSONResponse:
    request_id = request.headers.get("x-request-id", "")
    logger.warning(
        "database_request_failed",
        request_id=request_id or None,
        path=request.url.path,
        error_type=type(exc).__name__,
    )
    return JSONResponse(
        status_code=503,
        content={
            "detail": "Database temporarily unavailable",
            "request_id": request_id or None,
        },
        headers={"Retry-After": "5"},
    )


@app.exception_handler(Exception)
async def unhandled_exception_handler(request: Request, exc: Exception) -> JSONResponse:
    request_id = request.headers.get("x-request-id", "") or str(uuid4())
    logger.exception(
        "unhandled_application_exception",
        request_id=request_id,
        path=request.url.path,
    )
    return JSONResponse(
        status_code=500,
        content={"detail": "Internal server error", "request_id": request_id},
    )


@app.get("/health/live", tags=["health"], summary="Check process liveness")
async def liveness() -> dict[str, str]:
    """Return success while the API process can serve requests."""
    return {"status": "ok"}


@app.get("/health/ready", tags=["health"], summary="Check service readiness")
async def readiness() -> dict[str, str]:
    """Report ready only when PostgreSQL and Redis can answer health checks."""
    try:
        await check_database()
        await ping_queue()
    except Exception as exc:
        logger.warning("readiness_check_failed", error_type=type(exc).__name__)
        return JSONResponse(status_code=503, content={"status": "not_ready"})
    return {"status": "ready"}


@app.post("/jobs/probe", status_code=202, tags=["jobs"])
async def enqueue_probe_job() -> dict[str, str]:
    """Queue a harmless Redis worker probe and return its identifier."""
    job_id = await enqueue_probe()
    return {"status": "queued", "job_id": job_id}
