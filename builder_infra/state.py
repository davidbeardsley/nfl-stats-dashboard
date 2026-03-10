"""Local infrastructure state tracking for idempotent provisioning."""

from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass
from pathlib import Path

from builder_infra.spec import InfrastructureService


def fingerprint_service(service: InfrastructureService) -> str:
    payload = {
        "name": service.name,
        "type": service.service_type,
        "provider": service.provider,
        "required": service.required,
        "artifacts": list(service.artifacts),
        "credentials": list(service.credentials),
        "config": service.config,
    }
    return hashlib.sha256(
        json.dumps(payload, sort_keys=True).encode("utf-8")
    ).hexdigest()


@dataclass(frozen=True)
class ProvisionedServiceRecord:
    provider: str
    service_name: str
    request_fingerprint: str
    status: str
    artifacts: dict[str, str]
    credentials: dict[str, str]

    def is_reusable_for(self, service: InfrastructureService) -> bool:
        if self.status != "ready":
            return False
        if self.provider != service.provider or self.service_name != service.name:
            return False
        if self.request_fingerprint != fingerprint_service(service):
            return False

        return all(name in self.artifacts for name in service.artifacts) and all(
            name in self.credentials for name in service.credentials
        )


class ProvisioningStateStore:
    def __init__(self, path: Path):
        self.path = path

    def load_records(self) -> list[ProvisionedServiceRecord]:
        if not self.path.exists():
            return []

        payload = json.loads(self.path.read_text(encoding="utf-8"))
        records = payload.get("services", [])
        return [
            ProvisionedServiceRecord(
                provider=record["provider"],
                service_name=record["service_name"],
                request_fingerprint=record["request_fingerprint"],
                status=record["status"],
                artifacts=dict(record.get("artifacts", {})),
                credentials=dict(record.get("credentials", {})),
            )
            for record in records
        ]

    def save_records(self, records: list[ProvisionedServiceRecord]) -> None:
        self.path.parent.mkdir(parents=True, exist_ok=True)
        payload = {
            "services": [
                {
                    "provider": record.provider,
                    "service_name": record.service_name,
                    "request_fingerprint": record.request_fingerprint,
                    "status": record.status,
                    "artifacts": record.artifacts,
                    "credentials": record.credentials,
                }
                for record in records
            ]
        }
        self.path.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")

    def find_reusable_record(
        self, service: InfrastructureService
    ) -> ProvisionedServiceRecord | None:
        for record in self.load_records():
            if record.is_reusable_for(service):
                return record
        return None
