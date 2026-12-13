"""Remediation Planner: typed proposals, allowlists, parameter bounds, and hashing."""

import hashlib
import json
import re
from enum import StrEnum
from typing import Any
from pydantic import BaseModel, Field, field_validator


class RemediationActionType(StrEnum):
    ROLLOUT_RESTART = "kubernetes_rollout_restart"
    SCALE_DEPLOYMENT = "kubernetes_scale_deployment"


# Only allowlisted namespaces can ever be targeted for remediation
ALLOWED_NAMESPACES = {"opspilot", "demo-app"}

# Resource name regex: strictly valid Kubernetes resource name (RFC 1123)
K8S_NAME_RE = re.compile(r"^[a-z0-9]([-a-z0-9]*[a-z0-9])?$")

# Disallowed shell/manifest keywords to guard against injection attempts
PROHIBITED_SUBSTRINGS = {
    "sh", "bash", "zsh", "powershell", "pwsh", "cmd", "exec", "eval",
    "kubectl", "helm", "curl", "wget", "rm -", "drop", "truncate",
    "api_version", "kind:", "spec:", "apiVersion", "metadata:", "cat /",
    "/bin/", "/etc/", "base64", "|", ";", "&", "`", "$("
}


class RollbackPlan(BaseModel):
    action_type: RemediationActionType
    parameters: dict[str, Any] = Field(default_factory=dict)
    summary: str = Field(min_length=1, max_length=500)


class Precondition(BaseModel):
    metric_or_field: str = Field(min_length=1, max_length=120)
    operator: str = Field(pattern=r"^(eq|ne|gt|gte|lt|lte|exists)$")
    expected_value: Any


class RemediationProposal(BaseModel):
    action_type: RemediationActionType
    target_namespace: str = Field(min_length=1, max_length=63)
    target_resource: str = Field(min_length=1, max_length=63)
    parameters: dict[str, Any] = Field(default_factory=dict)
    summary: str = Field(min_length=5, max_length=1000)
    preconditions: list[Precondition] = Field(default_factory=list)
    rollback_plan: RollbackPlan | None = None

    @field_validator("target_namespace")
    @classmethod
    def validate_target_namespace(cls, value: str) -> str:
        value = value.strip().lower()
        if value not in ALLOWED_NAMESPACES:
            raise ValueError(
                f"Target namespace '{value}' is not allowlisted for remediation. "
                f"Allowed namespaces: {sorted(ALLOWED_NAMESPACES)}"
            )
        return value

    @field_validator("target_resource")
    @classmethod
    def validate_target_resource(cls, value: str) -> str:
        value = value.strip().lower()
        if not K8S_NAME_RE.fullmatch(value) or len(value) > 63:
            raise ValueError(
                f"Invalid target resource name '{value}'. Must be a valid DNS label <= 63 chars."
            )
        return value

    @field_validator("parameters")
    @classmethod
    def validate_parameters(cls, value: dict[str, Any], info) -> dict[str, Any]:
        serialized = json.dumps(value).lower()
        for probe in PROHIBITED_SUBSTRINGS:
            if probe in serialized:
                raise ValueError(
                    f"Parameter contains prohibited sequence or shell token: '{probe}'"
                )
        action_type = info.data.get("action_type")
        if action_type == RemediationActionType.SCALE_DEPLOYMENT:
            replicas = value.get("replicas")
            if replicas is None or not isinstance(replicas, int):
                raise ValueError("Scale deployment requires integer 'replicas' parameter")
            if not (1 <= replicas <= 10):
                raise ValueError(
                    f"Replicas must be bounded between 1 and 10 (requested: {replicas})"
                )
        elif action_type == RemediationActionType.ROLLOUT_RESTART:
            reason = value.get("reason", "remediation_restart")
            if not isinstance(reason, str) or len(reason) > 200:
                raise ValueError("Rollout restart optional 'reason' must be string <= 200 chars")
        return value

    def compute_payload_hash(self) -> str:
        canonical_dict = {
            "action_type": self.action_type.value,
            "target_namespace": self.target_namespace,
            "target_resource": self.target_resource,
            "parameters": self.parameters,
            "summary": self.summary,
            "preconditions": [p.model_dump() for p in self.preconditions],
            "rollback_plan": self.rollback_plan.model_dump() if self.rollback_plan else None,
        }
        raw_json = json.dumps(canonical_dict, sort_keys=True, separators=(",", ":"))
        return hashlib.sha256(raw_json.encode("utf-8")).hexdigest()

"""Remediation Planner: typed proposals, allowlists, parameter bounds, and hashing."""

import hashlib
import json
import re
from enum import StrEnum
from typing import Any
from pydantic import BaseModel, Field, field_validator


class RemediationActionType(StrEnum):
    ROLLOUT_RESTART = "kubernetes_rollout_restart"
    SCALE_DEPLOYMENT = "kubernetes_scale_deployment"


# Only allowlisted namespaces can ever be targeted for remediation
ALLOWED_NAMESPACES = {"opspilot", "demo-app"}

# Resource name regex: strictly valid Kubernetes resource name (RFC 1123)
K8S_NAME_RE = re.compile(r"^[a-z0-9]([-a-z0-9]*[a-z0-9])?$")

# Disallowed shell/manifest keywords to guard against injection attempts
PROHIBITED_SUBSTRINGS = {
    "sh", "bash", "zsh", "powershell", "pwsh", "cmd", "exec", "eval",
    "kubectl", "helm", "curl", "wget", "rm -", "drop", "truncate",
    "api_version", "kind:", "spec:", "apiVersion", "metadata:", "cat /",
    "/bin/", "/etc/", "base64", "|", ";", "&", "`", "$("
}


class RollbackPlan(BaseModel):
    action_type: RemediationActionType
    parameters: dict[str, Any] = Field(default_factory=dict)
    summary: str = Field(min_length=1, max_length=500)


class Precondition(BaseModel):
    metric_or_field: str = Field(min_length=1, max_length=120)
    operator: str = Field(pattern=r"^(eq|ne|gt|gte|lt|lte|exists)$")
    expected_value: Any


class RemediationProposal(BaseModel):
    action_type: RemediationActionType
    target_namespace: str = Field(min_length=1, max_length=63)
    target_resource: str = Field(min_length=1, max_length=63)
    parameters: dict[str, Any] = Field(default_factory=dict)
    summary: str = Field(min_length=5, max_length=1000)
    preconditions: list[Precondition] = Field(default_factory=list)
    rollback_plan: RollbackPlan | None = None

    @field_validator("target_namespace")
    @classmethod
    def validate_target_namespace(cls, value: str) -> str:
        value = value.strip().lower()
        if value not in ALLOWED_NAMESPACES:
            raise ValueError(
                f"Target namespace '{value}' is not allowlisted for remediation. "
                f"Allowed namespaces: {sorted(ALLOWED_NAMESPACES)}"
            )
        return value

    @field_validator("target_resource")
    @classmethod
    def validate_target_resource(cls, value: str) -> str:
        value = value.strip().lower()
        if not K8S_NAME_RE.fullmatch(value) or len(value) > 63:
            raise ValueError(
                f"Invalid target resource name '{value}'. Must be a valid DNS label <= 63 chars."
            )
        return value

    @field_validator("parameters")
    @classmethod
    def validate_parameters(cls, value: dict[str, Any], info) -> dict[str, Any]:
        serialized = json.dumps(value).lower()
        for probe in PROHIBITED_SUBSTRINGS:
            if probe in serialized:
                raise ValueError(
                    f"Parameter contains prohibited sequence or shell token: '{probe}'"
                )
        action_type = info.data.get("action_type")
        if action_type == RemediationActionType.SCALE_DEPLOYMENT:
            replicas = value.get("replicas")
            if replicas is None or not isinstance(replicas, int):
                raise ValueError("Scale deployment requires integer 'replicas' parameter")
            if not (1 <= replicas <= 10):
                raise ValueError(
                    f"Replicas must be bounded between 1 and 10 (requested: {replicas})"
                )
        elif action_type == RemediationActionType.ROLLOUT_RESTART:
            reason = value.get("reason", "remediation_restart")
            if not isinstance(reason, str) or len(reason) > 200:
                raise ValueError("Rollout restart optional 'reason' must be string <= 200 chars")
        return value

    def compute_payload_hash(self) -> str:
        canonical_dict = {
            "action_type": self.action_type.value,
            "target_namespace": self.target_namespace,
            "target_resource": self.target_resource,
            "parameters": self.parameters,
            "summary": self.summary,
            "preconditions": [p.model_dump() for p in self.preconditions],
            "rollback_plan": self.rollback_plan.model_dump() if self.rollback_plan else None,
        }
        raw_json = json.dumps(canonical_dict, sort_keys=True, separators=(",", ":"))
        return hashlib.sha256(raw_json.encode("utf-8")).hexdigest()

"""Remediation Planner: typed proposals, allowlists, parameter bounds, and hashing."""

import hashlib
import json
import re
from enum import StrEnum
from typing import Any
from pydantic import BaseModel, Field, field_validator


class RemediationActionType(StrEnum):
    ROLLOUT_RESTART = "kubernetes_rollout_restart"
    SCALE_DEPLOYMENT = "kubernetes_scale_deployment"


# Only allowlisted namespaces can ever be targeted for remediation
ALLOWED_NAMESPACES = {"opspilot", "demo-app"}

# Resource name regex: strictly valid Kubernetes resource name (RFC 1123)
K8S_NAME_RE = re.compile(r"^[a-z0-9]([-a-z0-9]*[a-z0-9])?$")

# Disallowed shell/manifest keywords to guard against injection attempts
PROHIBITED_SUBSTRINGS = {
    "sh", "bash", "zsh", "powershell", "pwsh", "cmd", "exec", "eval",
    "kubectl", "helm", "curl", "wget", "rm -", "drop", "truncate",
    "api_version", "kind:", "spec:", "apiVersion", "metadata:", "cat /",
    "/bin/", "/etc/", "base64", "|", ";", "&", "`", "$("
}


class RollbackPlan(BaseModel):
    action_type: RemediationActionType
    parameters: dict[str, Any] = Field(default_factory=dict)
    summary: str = Field(min_length=1, max_length=500)


class Precondition(BaseModel):
    metric_or_field: str = Field(min_length=1, max_length=120)
    operator: str = Field(pattern=r"^(eq|ne|gt|gte|lt|lte|exists)$")
    expected_value: Any


class RemediationProposal(BaseModel):
    action_type: RemediationActionType
    target_namespace: str = Field(min_length=1, max_length=63)
    target_resource: str = Field(min_length=1, max_length=63)
    parameters: dict[str, Any] = Field(default_factory=dict)
    summary: str = Field(min_length=5, max_length=1000)
    preconditions: list[Precondition] = Field(default_factory=list)
    rollback_plan: RollbackPlan | None = None

    @field_validator("target_namespace")
    @classmethod
    def validate_target_namespace(cls, value: str) -> str:
        value = value.strip().lower()
        if value not in ALLOWED_NAMESPACES:
            raise ValueError(
                f"Target namespace '{value}' is not allowlisted for remediation. "
                f"Allowed namespaces: {sorted(ALLOWED_NAMESPACES)}"
            )
        return value

    @field_validator("target_resource")
    @classmethod
    def validate_target_resource(cls, value: str) -> str:
        value = value.strip().lower()
        if not K8S_NAME_RE.fullmatch(value) or len(value) > 63:
            raise ValueError(
                f"Invalid target resource name '{value}'. Must be a valid DNS label <= 63 chars."
            )
        return value

    @field_validator("parameters")
    @classmethod
    def validate_parameters(cls, value: dict[str, Any], info) -> dict[str, Any]:
        # Validate that parameters don't contain arbitrary command or manifest inputs
        serialized = json.dumps(value).lower()
        for probe in PROHIBITED_SUBSTRINGS:
            # Check for shell metacharacters or dangerous tokens in parameters
            if probe in serialized:
                raise ValueError(
                    f"Parameter contains prohibited sequence or shell token: '{probe}'"
                )

        # Per action_type checks
        action_type = info.data.get("action_type")
        if action_type == RemediationActionType.SCALE_DEPLOYMENT:
            replicas = value.get("replicas")
            if replicas is None or not isinstance(replicas, int):
                raise ValueError("Scale deployment requires integer 'replicas' parameter")
            if not (1 <= replicas <= 10):
                raise ValueError(
                    f"Replicas must be bounded between 1 and 10 (requested: {replicas})"
                )
        elif action_type == RemediationActionType.ROLLOUT_RESTART:
            # Optional reason string only
            reason = value.get("reason", "remediation_restart")
            if not isinstance(reason, str) or len(reason) > 200:
                raise ValueError("Rollout restart optional 'reason' must be string <= 200 chars")

        return value

    def compute_payload_hash(self) -> str:
        """Calculate deterministic SHA-256 hash of the complete proposal payload."""
        canonical_dict = {
            "action_type": self.action_type.value,
            "target_namespace": self.target_namespace,
            "target_resource": self.target_resource,
            "parameters": self.parameters,
            "summary": self.summary,
            "preconditions": [p.model_dump() for p in self.preconditions],
            "rollback_plan": self.rollback_plan.model_dump() if self.rollback_plan else None,
        }
        raw_json = json.dumps(canonical_dict, sort_keys=True, separators=(",", ":"))
        return hashlib.sha256(raw_json.encode("utf-8")).hexdigest()

