"""Helpers for redacting secret values from logs and summaries."""

from __future__ import annotations

from collections.abc import Mapping

REDACTED = "[REDACTED]"


def redact_secret(value: str | None) -> str:
    if value is None:
        return REDACTED
    if not value:
        return ""
    return REDACTED


def redact_mapping(values: Mapping[str, str | None]) -> dict[str, str]:
    return {key: redact_secret(value) for key, value in values.items()}
