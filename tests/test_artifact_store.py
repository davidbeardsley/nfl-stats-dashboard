from builder_infra.artifact_store import ProvisioningArtifactStore
from builder_infra.redaction import REDACTED, redact_mapping, redact_secret
from builder_infra.supabase_management import SupabaseProjectCredentials


def test_artifact_store_writes_secret_bundle_under_local_directory(tmp_path):
    store = ProvisioningArtifactStore(tmp_path / ".builder-secrets")

    path = store.write_secret_bundle(
        "primary_db",
        SupabaseProjectCredentials(
            project_ref="abcd1234",
            url="https://abcd1234.supabase.co",
            api_base_url="https://abcd1234.supabase.co/rest/v1",
            database_host="db.abcd1234.supabase.co",
            database_password="db-pass",
            publishable_key="publishable-key",
            anon_key="anon-key",
            service_role_key="service-role-key",
            secret_key="secret-key",
        ),
    )

    assert path == tmp_path / ".builder-secrets" / "services" / "primary_db" / "credentials.json"
    assert store.read_secret_bundle("primary_db")["secret_key"] == "secret-key"


def test_redaction_helpers_mask_secret_values():
    assert redact_secret("secret-value") == REDACTED
    assert redact_secret("") == ""
    assert redact_mapping(
        {"database_password": "db-pass", "publishable_key": "publishable-key"}
    ) == {
        "database_password": REDACTED,
        "publishable_key": REDACTED,
    }


def test_artifact_store_writes_builder_runtime_context_and_env(tmp_path):
    store = ProvisioningArtifactStore(tmp_path / ".builder-secrets")

    context_path, env_path = store.write_builder_runtime(
        [
            {
                "name": "primary_db",
                "provider": "supabase",
                "mode": "reuse",
                "status": "ready",
                "requested_artifacts": ["builds/infra/supabase.env"],
                "requested_credentials": ["project_ref", "anon_key"],
                "resolved_artifacts": {
                    "builds/infra/supabase.env": "D:/builder/.builder-secrets/builder-infra.env"
                },
                "credentials": {
                    "project_ref": "abcd1234",
                    "anon_key": "anon-key",
                },
            }
        ]
    )

    assert context_path == tmp_path / ".builder-secrets" / "builder-infra.json"
    assert env_path == tmp_path / ".builder-secrets" / "builder-infra.env"
    assert '"name": "primary_db"' in context_path.read_text(encoding="utf-8")

    env_text = env_path.read_text(encoding="utf-8")
    assert 'PRIMARY_DB_PROVIDER="supabase"' in env_text
    assert 'PRIMARY_DB_PROJECT_REF="abcd1234"' in env_text
    assert (
        'PRIMARY_DB_ARTIFACT_BUILDS_INFRA_SUPABASE_ENV='
        '"D:/builder/.builder-secrets/builder-infra.env"'
    ) in env_text
