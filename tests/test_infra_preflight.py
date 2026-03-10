import json

from builder_infra.preflight import run_preflight
from builder_infra.spec import InfrastructureService
from builder_infra.state import fingerprint_service


def test_preflight_skips_when_no_hosted_database_is_requested(tmp_path):
    spec = """# Example
## Infrastructure
```json
{"services": []}
```
"""

    artifact_path = tmp_path / "infra.json"
    result = run_preflight(spec, artifact_path)

    assert result.requires_provisioning is False
    assert result.artifact_path is None
    assert result.builder_context_path is None
    assert result.builder_env_path is None
    assert result.request_count == 0
    assert result.reused_count == 0
    assert artifact_path.exists() is False


def test_preflight_writes_supabase_requests_for_required_database(tmp_path):
    spec = """# Example
## Infrastructure
```json
{
  "services": [
    {
      "name": "primary_db",
      "type": "database",
      "provider": "supabase",
      "required": true,
      "artifacts": ["builds/infra/supabase.env"],
      "credentials": ["project_ref", "db_url"],
      "region": "us-east-1"
    }
  ]
}
```
"""

    artifact_path = tmp_path / "infra.json"
    result = run_preflight(spec, artifact_path)

    assert result.requires_provisioning is True
    assert result.artifact_path == artifact_path
    assert result.builder_context_path == tmp_path / "builder-infra.json"
    assert result.builder_env_path == tmp_path / "builder-infra.env"
    assert result.request_count == 1
    assert result.reused_count == 0

    payload = json.loads(artifact_path.read_text(encoding="utf-8"))
    assert payload == {
        "services": [
            {
                "mode": "provision",
                "provider": "supabase",
                "service": {
                    "name": "primary_db",
                    "type": "database",
                    "artifacts": ["builds/infra/supabase.env"],
                    "credentials": ["project_ref", "db_url"],
                    "config": {"region": "us-east-1"},
                },
                "resolved_artifacts": {},
                "resolved_credentials": {},
            }
        ]
    }
    runtime_payload = json.loads(result.builder_context_path.read_text(encoding="utf-8"))
    assert runtime_payload["services"][0]["status"] == "pending"
    assert result.builder_env_path.read_text(encoding="utf-8").strip() != ""


def test_preflight_reuses_matching_state_records(tmp_path):
    spec = """# Example
## Infrastructure
```json
{
  "services": [
    {
      "name": "primary_db",
      "type": "database",
      "provider": "supabase",
      "required": true,
      "artifacts": ["builds/infra/supabase.env"],
      "credentials": ["project_ref", "db_url"]
    }
  ]
}
```
"""

    service = InfrastructureService(
        name="primary_db",
        service_type="database",
        provider="supabase",
        required=True,
        artifacts=("builds/infra/supabase.env",),
        credentials=("project_ref", "db_url"),
    )
    state_path = tmp_path / "infra-state.json"
    state_path.write_text(
        json.dumps(
            {
                "services": [
                    {
                        "provider": "supabase",
                        "service_name": "primary_db",
                        "request_fingerprint": fingerprint_service(service),
                        "status": "ready",
                        "artifacts": {
                            "builds/infra/supabase.env": "D:/secrets/supabase.env"
                        },
                        "credentials": {
                            "project_ref": "proj_123",
                            "db_url": "postgres://db"
                        }
                    }
                ]
            }
        )
        + "\n",
        encoding="utf-8",
    )

    artifact_path = tmp_path / "infra.json"
    result = run_preflight(spec, artifact_path, state_path)

    assert result.requires_provisioning is True
    assert result.request_count == 1
    assert result.reused_count == 1

    payload = json.loads(artifact_path.read_text(encoding="utf-8"))
    assert payload["services"][0]["mode"] == "reuse"
    assert payload["services"][0]["resolved_credentials"]["project_ref"] == "proj_123"

    runtime_payload = json.loads(result.builder_context_path.read_text(encoding="utf-8"))
    assert runtime_payload["services"][0]["status"] == "ready"
    assert runtime_payload["services"][0]["credentials"]["db_url"] == "postgres://db"
