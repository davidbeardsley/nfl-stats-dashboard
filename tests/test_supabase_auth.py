from builder_infra.supabase_auth import (
    SUPABASE_ACCESS_TOKEN_ENV,
    SupabaseAccessTokenStore,
)


def test_token_store_prefers_environment_variable(tmp_path):
    store = SupabaseAccessTokenStore(tmp_path / "token.bin")

    token = store.resolve({SUPABASE_ACCESS_TOKEN_ENV: "env-token"})

    assert token == "env-token"


def test_token_store_uses_local_secret_fallback(tmp_path, monkeypatch):
    store = SupabaseAccessTokenStore(tmp_path / "token.bin")
    monkeypatch.setattr(
        "builder_infra.secret_store.protect_bytes",
        lambda data: b"enc:" + data,
    )
    monkeypatch.setattr(
        "builder_infra.secret_store.unprotect_bytes",
        lambda data: data.removeprefix(b"enc:"),
    )

    store.save("persisted-token")

    assert store.resolve({}) == "persisted-token"


def test_token_store_build_env_sets_supabase_access_token(tmp_path, monkeypatch):
    store = SupabaseAccessTokenStore(tmp_path / "token.bin")
    monkeypatch.setattr(
        "builder_infra.secret_store.protect_bytes",
        lambda data: b"enc:" + data,
    )
    monkeypatch.setattr(
        "builder_infra.secret_store.unprotect_bytes",
        lambda data: data.removeprefix(b"enc:"),
    )
    store.save("persisted-token")

    env = store.build_env({})

    assert env[SUPABASE_ACCESS_TOKEN_ENV] == "persisted-token"
