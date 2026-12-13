"""Validated runtime settings for the OpsPilot API."""

from functools import lru_cache
from typing import Literal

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
    ai_provider: Literal["anthropic", "meta"] = "anthropic"
    anthropic_api_key: str | None = Field(default=None, repr=False)
    meta_api_key: str | None = Field(default=None, repr=False)
    anthropic_model: str = "claude-opus-5-5"
    meta_model: str = "muse-spark-1.3"
    ai_timeout_seconds: int = Field(default=30, ge=5, le=120)
    ai_max_output_tokens: int = Field(default=2048, ge=256, le=4096)
    ai_max_input_tokens: int = Field(default=12000, ge=1000, le=50000)
    ai_max_cost_usd: float = Field(default=1.0, gt=0, le=10)
    anthropic_input_usd_per_million_tokens: float = Field(default=4.0, ge=0)
    anthropic_output_usd_per_million_tokens: float = Field(default=20.0, ge=0)
    meta_input_usd_per_million_tokens: float = Field(default=1.25, ge=0)
    meta_output_usd_per_million_tokens: float = Field(default=4.25, ge=0)
    ai_max_turns: int = Field(default=4, ge=1, le=8)
    ai_max_tool_calls: int = Field(default=6, ge=0, le=12)
    ai_wall_clock_seconds: int = Field(default=60, ge=5, le=180)
    prometheus_url: str = (
        "http://kube-prometheus-stack-prometheus.monitoring.svc.cluster.local:9090"
    )
    loki_url: str = "http://loki-gateway.monitoring.svc.cluster.local"
    mcp_server_start_timeout_seconds: int = Field(default=30, ge=2, le=30)
    mcp_tool_timeout_seconds: int = Field(default=7, ge=1, le=30)
    mcp_max_result_bytes: int = Field(default=32768, ge=1024, le=131072)
    mcp_github_owner: str = "shouryasood"
    mcp_github_repository: str = "OPS_Pilot"
    mcp_github_token: str | None = Field(default=None, repr=False)
    mcp_github_api: str = "https://api.github.com"

    remediation_enabled: bool = False
    remediation_executor_timeout_seconds: int = Field(default=30, ge=5, le=300)
    remediation_approval_expiry_minutes: int = Field(default=30, ge=1, le=1440)
    remediation_allowed_namespaces: list[str] = Field(
        default_factory=lambda: ["opspilot", "demo-app"]
    )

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

    @field_validator("anthropic_model", "meta_model")
    @classmethod
    def validate_model(cls, value: str) -> str:
        value = value.strip()
        if not value or len(value) > 120:
            raise ValueError("must be a non-empty model identifier <=120 chars")
        return value

    @property
    def active_ai_api_key(self) -> str | None:
        return (
            self.meta_api_key if self.ai_provider == "meta" else self.anthropic_api_key
        )

    @property
    def active_ai_model(self) -> str:
        return self.meta_model if self.ai_provider == "meta" else self.anthropic_model

    @property
    def active_ai_input_rate(self) -> float:
        return (
            self.meta_input_usd_per_million_tokens
            if self.ai_provider == "meta"
            else self.anthropic_input_usd_per_million_tokens
        )

    @property
    def active_ai_output_rate(self) -> float:
        return (
            self.meta_output_usd_per_million_tokens
            if self.ai_provider == "meta"
            else self.anthropic_output_usd_per_million_tokens
        )


@lru_cache
def get_settings() -> Settings:
    return Settings()
