from builder_infra.spec import InfrastructurePlan, parse_infrastructure_plan


def test_parse_infrastructure_plan_defaults_to_empty_when_section_missing():
    spec = """# Example
## What to build
Something
## Success criteria
- [ ] Item
"""

    plan = parse_infrastructure_plan(spec)

    assert plan == InfrastructurePlan()
    assert plan.requires_hosted_database is False


def test_parse_infrastructure_plan_reads_machine_contract():
    spec = """# Example
## What to build
Something
## Infrastructure
```json
{
  "services": [
    {
      "name": "primary_db",
      "type": "database",
      "provider": "supabase",
      "required": true,
      "artifacts": [
        "builds/infra/supabase.env",
        "builds/infra/supabase.json"
      ],
      "credentials": [
        "project_ref",
        "db_url",
        "anon_key"
      ],
      "plan": "free"
    }
  ]
}
```
## Success criteria
- [ ] Item
"""

    plan = parse_infrastructure_plan(spec)

    assert plan.requires_hosted_database is True
    assert len(plan.services) == 1
    service = plan.services[0]
    assert service.name == "primary_db"
    assert service.service_type == "database"
    assert service.provider == "supabase"
    assert service.required is True
    assert service.artifacts == (
        "builds/infra/supabase.env",
        "builds/infra/supabase.json",
    )
    assert service.credentials == ("project_ref", "db_url", "anon_key")
    assert service.config == {"plan": "free"}


def test_parse_infrastructure_plan_rejects_missing_required_keys():
    spec = """# Example
## Infrastructure
```json
{
  "services": [
    {
      "name": "primary_db",
      "provider": "supabase",
      "required": true
    }
  ]
}
```
"""

    try:
        parse_infrastructure_plan(spec)
    except ValueError as exc:
        assert "missing required keys" in str(exc)
    else:
        raise AssertionError("Expected parse_infrastructure_plan to reject bad input")
