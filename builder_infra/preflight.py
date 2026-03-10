"""Framework-owned infrastructure preflight helpers."""

from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path

from builder_infra.providers import build_provider_registry
from builder_infra.spec import parse_infrastructure_plan
from builder_infra.state import ProvisioningStateStore


@dataclass(frozen=True)
class PreflightResult:
    requires_provisioning: bool
    artifact_path: Path | None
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
            request_count=0,
            reused_count=0,
        )

    registry = build_provider_registry()
    state_store = ProvisioningStateStore(state_path) if state_path else None
    requests = []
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
            }
        )

    artifact_path.parent.mkdir(parents=True, exist_ok=True)
    artifact_path.write_text(
        json.dumps({"services": requests}, indent=2) + "\n",
        encoding="utf-8",
    )
    return PreflightResult(
        requires_provisioning=True,
        artifact_path=artifact_path,
        request_count=len(requests),
        reused_count=reused_count,
    )
