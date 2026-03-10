"""Persistence helpers for local provisioning artifacts and secret bundles."""

from __future__ import annotations

import json
from dataclasses import asdict, is_dataclass
from pathlib import Path
from typing import Any


class ProvisioningArtifactStore:
    def __init__(self, root: Path):
        self.root = root

    @property
    def state_path(self) -> Path:
        return self.root / "infrastructure.state.json"

    def write_secret_bundle(self, service_name: str, payload: Any) -> Path:
        path = self.root / "services" / service_name / "credentials.json"
        path.parent.mkdir(parents=True, exist_ok=True)
        serialized = self._serialize(payload)
        path.write_text(json.dumps(serialized, indent=2) + "\n", encoding="utf-8")
        return path

    def read_secret_bundle(self, service_name: str) -> dict[str, Any]:
        path = self.root / "services" / service_name / "credentials.json"
        return json.loads(path.read_text(encoding="utf-8"))

    @staticmethod
    def _serialize(payload: Any) -> Any:
        if is_dataclass(payload):
            return asdict(payload)
        return payload
