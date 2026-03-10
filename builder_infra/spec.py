"""Structured infrastructure contract parsing for builds/program.md."""

from __future__ import annotations

import json
import re
from dataclasses import dataclass, field
from typing import Any


@dataclass(frozen=True)
class InfrastructureService:
    name: str
    service_type: str
    provider: str
    required: bool
    artifacts: tuple[str, ...] = ()
    credentials: tuple[str, ...] = ()
    config: dict[str, Any] = field(default_factory=dict)


@dataclass(frozen=True)
class InfrastructurePlan:
    services: tuple[InfrastructureService, ...] = ()

    @property
    def requires_hosted_database(self) -> bool:
        return any(
            service.required and service.service_type == "database"
            for service in self.services
        )


def parse_infrastructure_plan(spec: str) -> InfrastructurePlan:
    """Parse the structured infrastructure contract from builds/program.md."""
    match = re.search(
        r"^## Infrastructure\s*\n```json\s*\n(.*?)\n```",
        spec,
        re.MULTILINE | re.DOTALL,
    )
    if not match:
        return InfrastructurePlan()

    payload = json.loads(match.group(1))
    services = payload.get("services", [])
    if not isinstance(services, list):
        raise ValueError("Infrastructure contract must contain a services array")

    parsed_services = []
    for index, service in enumerate(services, start=1):
        if not isinstance(service, dict):
            raise ValueError(f"Infrastructure service #{index} must be an object")

        missing = [
            key for key in ("name", "type", "provider", "required")
            if key not in service
        ]
        if missing:
            missing_keys = ", ".join(missing)
            raise ValueError(
                f"Infrastructure service #{index} missing required keys: "
                f"{missing_keys}"
            )

        artifacts = service.get("artifacts", [])
        credentials = service.get("credentials", [])
        if not isinstance(artifacts, list) or not all(
            isinstance(item, str) for item in artifacts
        ):
            raise ValueError(
                f"Infrastructure service #{index} artifacts must be a string array"
            )
        if not isinstance(credentials, list) or not all(
            isinstance(item, str) for item in credentials
        ):
            raise ValueError(
                f"Infrastructure service #{index} credentials must be a string array"
            )

        parsed_services.append(
            InfrastructureService(
                name=str(service["name"]),
                service_type=str(service["type"]),
                provider=str(service["provider"]),
                required=bool(service["required"]),
                artifacts=tuple(artifacts),
                credentials=tuple(credentials),
                config={
                    key: value
                    for key, value in service.items()
                    if key not in {
                        "name",
                        "type",
                        "provider",
                        "required",
                        "artifacts",
                        "credentials",
                    }
                },
            )
        )

    return InfrastructurePlan(services=tuple(parsed_services))
