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

    @property
    def builder_context_path(self) -> Path:
        return self.root / "builder-infra.json"

    @property
    def builder_env_path(self) -> Path:
        return self.root / "builder-infra.env"

    def write_secret_bundle(self, service_name: str, payload: Any) -> Path:
        path = self.root / "services" / service_name / "credentials.json"
        path.parent.mkdir(parents=True, exist_ok=True)
        serialized = self._serialize(payload)
        path.write_text(json.dumps(serialized, indent=2) + "\n", encoding="utf-8")
        return path

    def read_secret_bundle(self, service_name: str) -> dict[str, Any]:
        path = self.root / "services" / service_name / "credentials.json"
        return json.loads(path.read_text(encoding="utf-8"))

    def write_builder_runtime(
        self, services: list[dict[str, Any]]
    ) -> tuple[Path, Path]:
        self.root.mkdir(parents=True, exist_ok=True)
        context_payload = {"services": services}
        self.builder_context_path.write_text(
            json.dumps(context_payload, indent=2) + "\n",
            encoding="utf-8",
        )

        lines = []
        for service in services:
            prefix = self._env_prefix(str(service["name"]))
            lines.append(f"{prefix}_PROVIDER={self._env_value(str(service['provider']))}")
            lines.append(f"{prefix}_MODE={self._env_value(str(service['mode']))}")
            lines.append(f"{prefix}_STATUS={self._env_value(str(service['status']))}")

            for key, value in sorted(service.get("resolved_artifacts", {}).items()):
                env_name = self._env_prefix(key)
                lines.append(f"{prefix}_ARTIFACT_{env_name}={self._env_value(str(value))}")

            for key, value in sorted(service.get("credentials", {}).items()):
                env_name = self._env_prefix(key)
                lines.append(f"{prefix}_{env_name}={self._env_value(str(value))}")

        content = "\n".join(lines)
        if content:
            content += "\n"
        self.builder_env_path.write_text(content, encoding="utf-8")
        return self.builder_context_path, self.builder_env_path

    @staticmethod
    def _serialize(payload: Any) -> Any:
        if is_dataclass(payload):
            return asdict(payload)
        return payload

    @staticmethod
    def _env_prefix(value: str) -> str:
        cleaned = [
            character if character.isalnum() else "_"
            for character in value.upper()
        ]
        normalized = "".join(cleaned).strip("_")
        return normalized or "VALUE"

    @staticmethod
    def _env_value(value: str) -> str:
        escaped = value.replace("\\", "\\\\").replace('"', '\\"')
        return f'"{escaped}"'
