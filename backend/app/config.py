"""Validated runtime settings for the OpsPilot API."""

from functools import lru_cache

from pydantic import Field, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_prefix="OPSPILOT_BACKEND_",
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    app_name: str = "OpsPilot API"
    environment: str = "local"
    log_level: str = "INFO"
    cors_origins: list[str] = Field(default_factory=lambda: ["http://localhost:5173"])
    database_url: str = "postgresql+asyncpg://opspilot_app:local-only-change-me@postgresql.data.svc.cluster.local:5432/opspilot"
    database_pool_size: int = Field(default=5, ge=1, le=20)
    database_max_overflow: int = Field(default=5, ge=0, le=20)
    redis_url: str = "redis://:local-only-change-me@redis.data.svc.cluster.local:6379/0"
    claude_api_key: str | None = Field(default=None, repr=False)
    claude_model: str = "claude-opus-5-5"
    claude_timeout_seconds: int = Field(default=30, ge=5, le=120)
    claude_max_output_tokens: int = Field(default=2048, ge=256, le=4096)
    claude_max_input_tokens: int = Field(default=12000, ge=1000, le=50000)
    claude_max_cost_usd: float = Field(default=1.0, gt=0, le=10)
    claude_input_usd_per_million_tokens: float = Field(default=4.0, ge=0)
    claude_output_usd_per_million_tokens: float = Field(default=20.0, ge=0)
    claude_max_turns: int = Field(default=4, ge=1, le=8)
    claude_max_tool_calls: int = Field(default=6, ge=0, le=12)
    claude_wall_clock_seconds: int = Field(default=60, ge=5, le=180)
    prometheus_url: str = (
        "http://kube-prometheus-stack-prometheus.monitoring.svc.cluster.local:9090"
    )
    loki_url: str = "http://loki-gateway.monitoring.svc.cluster.local"

    @field_validator("app_name", "environment")
    @classmethod
    def reject_blank_values(cls, value: str) -> str:
        value = value.strip()
        if not value:
            raise ValueError("must not be blank")
        return value

    @field_validator("log_level")
    @classmethod
    def normalize_log_level(cls, value: str) -> str:
        normalized = value.upper().strip()
        if normalized not in {"DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"}:
            raise ValueError("must be DEBUG, INFO, WARNING, ERROR, or CRITICAL")
        return normalized

    @field_validator("cors_origins")
    @classmethod
    def validate_cors_origins(cls, origins: list[str]) -> list[str]:
        cleaned = [origin.strip().rstrip("/") for origin in origins if origin.strip()]
        if "*" in cleaned:
            raise ValueError("wildcard CORS origins are not allowed")
        return cleaned

    @field_validator("claude_model")
    @classmethod
    def validate_claude_model(cls, value: str) -> str:
        value = value.strip()
        if not value or len(value) > 120:
            raise ValueError("must be a non-empty model identifier <=120 chars")
        return value


@lru_cache
def get_settings() -> Settings:
    return Settings()
