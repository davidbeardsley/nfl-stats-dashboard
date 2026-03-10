"""Supabase personal access token helpers for local automation."""

from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path

from builder_infra.secret_store import LocalSecretStore

SUPABASE_ACCESS_TOKEN_ENV = "SUPABASE_ACCESS_TOKEN"


@dataclass(frozen=True)
class SupabaseAccessToken:
    value: str
    source: str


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

    def obtain(
        self,
        *,
        personal_access_token: str | None = None,
        environ: dict[str, str] | None = None,
        persist: bool = True,
    ) -> SupabaseAccessToken | None:
        env = os.environ if environ is None else environ
        env_token = env.get(SUPABASE_ACCESS_TOKEN_ENV)
        if env_token:
            if persist:
                self.save(env_token)
            return SupabaseAccessToken(value=env_token, source="environment")

        if personal_access_token:
            if persist:
                self.save(personal_access_token)
            return SupabaseAccessToken(
                value=personal_access_token,
                source="post-signup-automation",
            )

        stored_token = self.load()
        if stored_token:
            return SupabaseAccessToken(value=stored_token, source="local-store")
        return None

    def build_env(self, environ: dict[str, str] | None = None) -> dict[str, str]:
        env = dict(os.environ if environ is None else environ)
        token = self.resolve(env)
        if token:
            env[SUPABASE_ACCESS_TOKEN_ENV] = token
        return env

    def build_login_command(
        self,
        *,
        personal_access_token: str | None = None,
        environ: dict[str, str] | None = None,
        executable: str = "supabase",
    ) -> list[str] | None:
        token = self.obtain(
            personal_access_token=personal_access_token,
            environ=environ,
        )
        if token is None:
            return None
        return [executable, "login", "--token", token.value]
