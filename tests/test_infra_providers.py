from builder_infra.providers import (
    ProviderRegistry,
    SupabaseProvider,
    build_provider_registry,
)
from builder_infra.spec import InfrastructureService


def test_registry_resolves_supabase_database_services():
    service = InfrastructureService(
        name="primary_db",
        service_type="database",
        provider="supabase",
        required=True,
    )

    registry = build_provider_registry()
    provider = registry.resolve(service)

    assert isinstance(provider, SupabaseProvider)
    assert provider.create_request(service).service == service


def test_registry_rejects_unknown_provider():
    registry = ProviderRegistry(providers=[])

    try:
        registry.get("supabase")
    except ValueError as exc:
        assert "Unsupported infrastructure provider" in str(exc)
    else:
        raise AssertionError("Expected unknown provider lookup to fail")


def test_registry_rejects_unsupported_service_type():
    service = InfrastructureService(
        name="cache",
        service_type="redis",
        provider="supabase",
        required=True,
    )

    registry = build_provider_registry()

    try:
        registry.resolve(service)
    except ValueError as exc:
        assert "does not support service type" in str(exc)
    else:
        raise AssertionError("Expected unsupported service type to fail")
