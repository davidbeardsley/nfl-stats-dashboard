"""Framework-owned infrastructure preflight helpers."""

from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path

from builder_infra.artifact_store import ProvisioningArtifactStore
from builder_infra.providers import build_provider_registry
from builder_infra.spec import parse_infrastructure_plan
from builder_infra.state import ProvisioningStateStore


@dataclass(frozen=True)
class PreflightResult:
    requires_provisioning: bool
    artifact_path: Path | None
    builder_context_path: Path | None
    builder_env_path: Path | None
    request_count: int
    reused_count: int


def run_preflight(
    spec: str, artifact_path: Path, state_path: Path | None = None
) -> PreflightResult:
    """Resolve requested infrastructure and persist a preflight manifest."""
    plan = parse_infrastructure_plan(spec)
    if not plan.requires_hosted_database:
        return PreflightResult(
            requires_provisioning=False,
            artifact_path=None,
            builder_context_path=None,
            builder_env_path=None,
            request_count=0,
            reused_count=0,
        )

    registry = build_provider_registry()
    state_store = ProvisioningStateStore(state_path) if state_path else None
    artifact_store = (
        ProvisioningArtifactStore(state_path.parent) if state_path else None
    )
    requests = []
    runtime_services = []
    reused_count = 0
    for service in plan.services:
        if not service.required:
            continue
        provider = registry.resolve(service)
        reusable_record = (
            state_store.find_reusable_record(service) if state_store else None
        )
        mode = "reuse" if reusable_record else "provision"
        if reusable_record:
            reused_count += 1
        request = provider.create_request(service)
        resolved_artifacts = (
            dict(reusable_record.artifacts) if reusable_record else {}
        )
        resolved_credentials = (
            dict(reusable_record.credentials) if reusable_record else {}
        )
        requests.append(
            {
                "mode": mode,
                "provider": provider.name,
                "service": {
                    "name": request.service.name,
                    "type": request.service.service_type,
                    "artifacts": list(request.service.artifacts),
                    "credentials": list(request.service.credentials),
                    "config": request.service.config,
                },
                "resolved_artifacts": resolved_artifacts,
                "resolved_credentials": resolved_credentials,
            }
        )
        runtime_services.append(
            {
                "name": request.service.name,
                "provider": provider.name,
                "mode": mode,
                "status": "ready" if reusable_record else "pending",
                "requested_artifacts": list(request.service.artifacts),
                "requested_credentials": list(request.service.credentials),
                "resolved_artifacts": resolved_artifacts,
                "credentials": resolved_credentials,
            }
        )

    artifact_path.parent.mkdir(parents=True, exist_ok=True)
    artifact_path.write_text(
        json.dumps({"services": requests}, indent=2) + "\n",
        encoding="utf-8",
    )
    builder_context_path = None
    builder_env_path = None
    if artifact_store is not None:
        builder_context_path, builder_env_path = artifact_store.write_builder_runtime(
            runtime_services
        )
    return PreflightResult(
        requires_provisioning=True,
        artifact_path=artifact_path,
        builder_context_path=builder_context_path,
        builder_env_path=builder_env_path,
        request_count=len(requests),
        reused_count=reused_count,
    )
