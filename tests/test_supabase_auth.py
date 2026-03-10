from builder_infra.supabase_auth import (
    SUPABASE_ACCESS_TOKEN_ENV,
    SupabaseAccessToken,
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


def test_obtain_persists_post_signup_token_for_local_reuse(tmp_path, monkeypatch):
    store = SupabaseAccessTokenStore(tmp_path / "token.bin")
    monkeypatch.setattr(
        "builder_infra.secret_store.protect_bytes",
        lambda data: b"enc:" + data,
    )
    monkeypatch.setattr(
        "builder_infra.secret_store.unprotect_bytes",
        lambda data: data.removeprefix(b"enc:"),
    )

    token = store.obtain(personal_access_token="fresh-token", environ={})

    assert token == SupabaseAccessToken(
        value="fresh-token",
        source="post-signup-automation",
    )
    assert store.load() == "fresh-token"


def test_obtain_persists_environment_token_when_requested(tmp_path, monkeypatch):
    store = SupabaseAccessTokenStore(tmp_path / "token.bin")
    monkeypatch.setattr(
        "builder_infra.secret_store.protect_bytes",
        lambda data: b"enc:" + data,
    )
    monkeypatch.setattr(
        "builder_infra.secret_store.unprotect_bytes",
        lambda data: data.removeprefix(b"enc:"),
    )

    token = store.obtain(environ={SUPABASE_ACCESS_TOKEN_ENV: "env-token"})

    assert token == SupabaseAccessToken(value="env-token", source="environment")
    assert store.load() == "env-token"


def test_build_login_command_uses_official_supabase_login_token_flag(
    tmp_path, monkeypatch
):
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

    command = store.build_login_command()

    assert command == ["supabase", "login", "--token", "persisted-token"]
