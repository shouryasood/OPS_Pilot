"""Shared allowlists and bounded JSON handling for MCP tools."""

import json
import re
from typing import Any

ALLOWED_NAMESPACES = frozenset({"opspilot", "monitoring", "data", "demo-app"})
DNS_LABEL = re.compile(r"^[a-z0-9](?:[-a-z0-9]{0,61}[a-z0-9])?$")
RESOURCE_NAME = re.compile(r"^[a-z0-9](?:[-a-z0-9.]{0,251}[a-z0-9])?$")
SECRET_VALUE = re.compile(
    r"(?i)(api[_-]?key|token|password|authorization|cookie)\s*[:=]\s*[^\s,;]+"
)
SENSITIVE_KEY = re.compile(
    r"(?i)(api[_-]?key|token|password|authorization|cookie|secret|credential|payment[_-]?body)"
)


def validate_namespace(namespace: str) -> str:
    if namespace not in ALLOWED_NAMESPACES:
        raise ValueError("namespace is outside the MCP allowlist")
    return namespace


def validate_resource_name(name: str) -> str:
    if not RESOURCE_NAME.fullmatch(name):
        raise ValueError("resource name has an invalid format")
    return name


def redact(value: Any) -> Any:
    if isinstance(value, dict):
        return {
            str(key): "[REDACTED]" if SENSITIVE_KEY.search(str(key)) else redact(item)
            for key, item in value.items()
        }
    if isinstance(value, list):
        return [redact(item) for item in value[:200]]
    if isinstance(value, str):
        return SECRET_VALUE.sub(r"\1=[REDACTED]", value[:12000])
    return value


def bounded_object(value: Any, max_bytes: int = 32768) -> dict[str, Any]:
    if not isinstance(value, dict):
        raise ValueError("MCP tool output must be a JSON object")
    safe = redact(value)
    encoded = json.dumps(safe, ensure_ascii=False, separators=(",", ":"))
    if len(encoded.encode("utf-8")) > max_bytes:
        raise ValueError("MCP tool output exceeds the configured byte limit")
    return safe
