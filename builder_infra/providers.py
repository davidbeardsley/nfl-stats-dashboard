"""Provisioning provider abstractions and built-in provider registry."""

from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass
from pathlib import Path

from builder_infra.spec import InfrastructureService
from builder_infra.supabase_bootstrap import (
    SupabaseBootstrapWorkspace,
    create_fresh_bootstrap_workspace,
)


@dataclass(frozen=True)
class ProvisioningRequest:
    service: InfrastructureService


class InfrastructureProvider(ABC):
    """Base class for infrastructure providers."""

    name: str
    supported_service_types: tuple[str, ...] = ()

    def supports(self, service: InfrastructureService) -> bool:
        return (
            service.provider == self.name
            and service.service_type in self.supported_service_types
        )

    @abstractmethod
    def create_request(self, service: InfrastructureService) -> ProvisioningRequest:
        """Normalize a spec service into a provider-specific request."""


class SupabaseProvider(InfrastructureProvider):
    """Provider adapter for Supabase-managed infrastructure requests."""

    name = "supabase"
    supported_service_types = ("database",)

    def create_request(self, service: InfrastructureService) -> ProvisioningRequest:
        if not self.supports(service):
            raise ValueError(
                "SupabaseProvider only supports services with "
                "provider='supabase' and type='database'"
            )
        return ProvisioningRequest(service=service)

    def create_bootstrap_workspace(
        self, root: Path, session_id: str
    ) -> SupabaseBootstrapWorkspace:
        return create_fresh_bootstrap_workspace(root, session_id)


class ProviderRegistry:
    """Resolve infrastructure services to registered providers."""

    def __init__(self, providers: list[InfrastructureProvider]):
        self._providers = {provider.name: provider for provider in providers}

    def get(self, name: str) -> InfrastructureProvider:
        try:
            return self._providers[name]
        except KeyError as exc:
            raise ValueError(f"Unsupported infrastructure provider: {name}") from exc

    def resolve(self, service: InfrastructureService) -> InfrastructureProvider:
        provider = self.get(service.provider)
        if not provider.supports(service):
            raise ValueError(
                f"Provider '{service.provider}' does not support service type "
                f"'{service.service_type}'"
            )
        return provider


def build_provider_registry() -> ProviderRegistry:
    return ProviderRegistry(providers=[SupabaseProvider()])
