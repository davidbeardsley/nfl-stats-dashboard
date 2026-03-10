"""Supabase access token resolution for local automation."""

from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path

from builder_infra.secret_store import LocalSecretStore

SUPABASE_ACCESS_TOKEN_ENV = "SUPABASE_ACCESS_TOKEN"


@dataclass
class SupabaseAccessTokenStore:
    path: Path

    def save(self, token: str) -> None:
        LocalSecretStore(self.path).save_text(token)

    def load(self) -> str | None:
        return LocalSecretStore(self.path).load_text()

    def resolve(self, environ: dict[str, str] | None = None) -> str | None:
        env = os.environ if environ is None else environ
        token = env.get(SUPABASE_ACCESS_TOKEN_ENV)
        if token:
            return token
        return self.load()

    def build_env(self, environ: dict[str, str] | None = None) -> dict[str, str]:
        env = dict(os.environ if environ is None else environ)
        token = self.resolve(env)
        if token:
            env[SUPABASE_ACCESS_TOKEN_ENV] = token
        return env
