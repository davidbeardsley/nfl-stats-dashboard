import json

from builder_infra.preflight import run_preflight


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
    assert result.request_count == 0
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
    assert result.request_count == 1

    payload = json.loads(artifact_path.read_text(encoding="utf-8"))
    assert payload == {
        "services": [
            {
                "provider": "supabase",
                "service": {
                    "name": "primary_db",
                    "type": "database",
                    "artifacts": ["builds/infra/supabase.env"],
                    "credentials": ["project_ref", "db_url"],
                    "config": {"region": "us-east-1"},
                },
            }
        ]
    }
