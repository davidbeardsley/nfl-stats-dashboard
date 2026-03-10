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
