from builder_infra.spec import InfrastructureService
from builder_infra.state import (
    ProvisionedServiceRecord,
    ProvisioningStateStore,
    fingerprint_service,
)


def test_state_store_finds_reusable_matching_record(tmp_path):
    service = InfrastructureService(
        name="primary_db",
        service_type="database",
        provider="supabase",
        required=True,
        artifacts=("builds/infra/supabase.env",),
        credentials=("project_ref", "db_url"),
    )
    record = ProvisionedServiceRecord(
        provider="supabase",
        service_name="primary_db",
        request_fingerprint=fingerprint_service(service),
        status="ready",
        artifacts={"builds/infra/supabase.env": "D:/secrets/supabase.env"},
        credentials={"project_ref": "proj_123", "db_url": "postgres://db"},
    )
    store = ProvisioningStateStore(tmp_path / "state.json")
    store.save_records([record])

    reused = store.find_reusable_record(service)

    assert reused == record


def test_state_store_rejects_incomplete_records(tmp_path):
    service = InfrastructureService(
        name="primary_db",
        service_type="database",
        provider="supabase",
        required=True,
        artifacts=("builds/infra/supabase.env",),
        credentials=("project_ref", "db_url"),
    )
    record = ProvisionedServiceRecord(
        provider="supabase",
        service_name="primary_db",
        request_fingerprint=fingerprint_service(service),
        status="ready",
        artifacts={},
        credentials={"project_ref": "proj_123"},
    )
    store = ProvisioningStateStore(tmp_path / "state.json")
    store.save_records([record])

    reused = store.find_reusable_record(service)

    assert reused is None
