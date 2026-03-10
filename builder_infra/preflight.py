"""Framework-owned infrastructure preflight helpers."""

from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path

from builder_infra.providers import build_provider_registry
from builder_infra.spec import parse_infrastructure_plan


@dataclass(frozen=True)
class PreflightResult:
    requires_provisioning: bool
    artifact_path: Path | None
    request_count: int


def run_preflight(spec: str, artifact_path: Path) -> PreflightResult:
    """Resolve requested infrastructure and persist a preflight manifest."""
    plan = parse_infrastructure_plan(spec)
    if not plan.requires_hosted_database:
        return PreflightResult(
            requires_provisioning=False,
            artifact_path=None,
            request_count=0,
        )

    registry = build_provider_registry()
    requests = []
    for service in plan.services:
        if not service.required:
            continue
        provider = registry.resolve(service)
        request = provider.create_request(service)
        requests.append(
            {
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
    )
