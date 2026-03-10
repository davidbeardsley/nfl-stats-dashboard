"""Infrastructure provisioning contracts and provider registry."""

from builder_infra.providers import (
    InfrastructureProvider,
    ProviderRegistry,
    SupabaseProvider,
    build_provider_registry,
)
from builder_infra.preflight import PreflightResult, run_preflight
from builder_infra.secret_store import LocalSecretStore
from builder_infra.spec import (
    InfrastructurePlan,
    InfrastructureService,
    parse_infrastructure_plan,
)
from builder_infra.state import (
    ProvisionedServiceRecord,
    ProvisioningStateStore,
    fingerprint_service,
)
from builder_infra.supabase_bootstrap import (
    SupabaseBootstrapWorkspace,
    create_fresh_bootstrap_workspace,
)
from builder_infra.supabase_auth import (
    SUPABASE_ACCESS_TOKEN_ENV,
    SupabaseAccessToken,
    SupabaseAccessTokenStore,
)

__all__ = [
    "InfrastructurePlan",
    "InfrastructureProvider",
    "InfrastructureService",
    "LocalSecretStore",
    "PreflightResult",
    "ProvisionedServiceRecord",
    "ProvisioningStateStore",
    "ProviderRegistry",
    "SUPABASE_ACCESS_TOKEN_ENV",
    "SupabaseAccessToken",
    "SupabaseProvider",
    "SupabaseAccessTokenStore",
    "SupabaseBootstrapWorkspace",
    "build_provider_registry",
    "create_fresh_bootstrap_workspace",
    "fingerprint_service",
    "parse_infrastructure_plan",
    "run_preflight",
]
