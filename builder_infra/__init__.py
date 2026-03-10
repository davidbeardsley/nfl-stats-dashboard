"""Infrastructure provisioning contracts and provider registry."""

from builder_infra.providers import (
    InfrastructureProvider,
    ProviderRegistry,
    SupabaseProvider,
    build_provider_registry,
)
from builder_infra.preflight import PreflightResult, run_preflight
from builder_infra.spec import (
    InfrastructurePlan,
    InfrastructureService,
    parse_infrastructure_plan,
)

__all__ = [
    "InfrastructurePlan",
    "InfrastructureProvider",
    "InfrastructureService",
    "PreflightResult",
    "ProviderRegistry",
    "SupabaseProvider",
    "build_provider_registry",
    "parse_infrastructure_plan",
    "run_preflight",
]
