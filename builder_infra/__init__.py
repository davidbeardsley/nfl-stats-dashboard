"""Infrastructure provisioning contracts and provider registry."""

from builder_infra.providers import (
    InfrastructureProvider,
    ProviderRegistry,
    SupabaseProvider,
    build_provider_registry,
)
from builder_infra.preflight import PreflightResult, run_preflight
from builder_infra.artifact_store import ProvisioningArtifactStore
from builder_infra.redaction import REDACTED, redact_mapping, redact_secret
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
from builder_infra.supabase_management import (
    FREE_PROJECT_LIMIT,
    FREE_INSTANCE_SIZE,
    FREE_PLAN,
    SUPABASE_MANAGEMENT_API_URL,
    SupabaseApiKey,
    SupabaseFreeTierCapacity,
    SupabaseFreeTierLimitError,
    SupabaseManagementClient,
    SupabaseManagementError,
    SupabaseOrganization,
    SupabaseOrganizationMember,
    SupabaseProject,
    SupabaseProjectCredentials,
    SupabaseProjectCreateRequest,
    build_supabase_org_create_command,
    build_supabase_orgs_list_command,
    build_supabase_projects_create_command,
)

__all__ = [
    "FREE_PROJECT_LIMIT",
    "FREE_INSTANCE_SIZE",
    "FREE_PLAN",
    "InfrastructurePlan",
    "InfrastructureProvider",
    "InfrastructureService",
    "LocalSecretStore",
    "PreflightResult",
    "ProvisioningArtifactStore",
    "ProvisionedServiceRecord",
    "ProvisioningStateStore",
    "ProviderRegistry",
    "REDACTED",
    "SUPABASE_ACCESS_TOKEN_ENV",
    "SUPABASE_MANAGEMENT_API_URL",
    "SupabaseAccessToken",
    "SupabaseApiKey",
    "SupabaseFreeTierCapacity",
    "SupabaseFreeTierLimitError",
    "SupabaseProvider",
    "SupabaseAccessTokenStore",
    "SupabaseBootstrapWorkspace",
    "SupabaseManagementClient",
    "SupabaseManagementError",
    "SupabaseOrganization",
    "SupabaseOrganizationMember",
    "SupabaseProject",
    "SupabaseProjectCredentials",
    "SupabaseProjectCreateRequest",
    "build_provider_registry",
    "build_supabase_org_create_command",
    "build_supabase_orgs_list_command",
    "build_supabase_projects_create_command",
    "create_fresh_bootstrap_workspace",
    "fingerprint_service",
    "parse_infrastructure_plan",
    "redact_mapping",
    "redact_secret",
    "run_preflight",
]
