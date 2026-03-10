"""Official Supabase Management API and CLI helpers for provisioning."""

from __future__ import annotations

import json
import time
from dataclasses import dataclass
from typing import Any, Callable
from urllib import error, request

SUPABASE_MANAGEMENT_API_URL = "https://api.supabase.com"
FREE_PLAN = "free"
FREE_INSTANCE_SIZE = "nano"
ADMIN_ROLES = frozenset({"owner", "administrator"})
FREE_PROJECT_LIMIT = 2
NON_COUNTING_PROJECT_STATUSES = frozenset({"INACTIVE"})
READY_PROJECT_STATUSES = frozenset({"ACTIVE_HEALTHY"})


class SupabaseManagementError(RuntimeError):
    """Raised when Supabase management operations cannot be completed."""


class SupabaseFreeTierLimitError(SupabaseManagementError):
    """Raised when free-tier project capacity is unavailable."""

    def __init__(self, reason: str, message: str):
        super().__init__(message)
        self.reason = reason


@dataclass(frozen=True)
class SupabaseOrganization:
    id: str
    slug: str
    name: str
    plan: str | None = None


@dataclass(frozen=True)
class SupabaseOrganizationMember:
    user_id: str
    user_name: str
    email: str
    role_name: str

    @property
    def is_admin(self) -> bool:
        return self.role_name.strip().lower() in ADMIN_ROLES


@dataclass(frozen=True)
class SupabaseProjectCreateRequest:
    name: str
    organization_id: str
    db_password: str
    region: str
    instance_size: str = FREE_INSTANCE_SIZE


@dataclass(frozen=True)
class SupabaseProject:
    id: str
    organization_id: str
    name: str
    region: str
    status: str
    ref: str | None = None
    database_host: str | None = None


@dataclass(frozen=True)
class SupabaseApiKey:
    name: str
    key: str
    key_type: str


@dataclass(frozen=True)
class SupabaseProjectCredentials:
    project_ref: str
    url: str
    api_base_url: str
    database_host: str
    database_password: str
    publishable_key: str | None
    anon_key: str | None
    service_role_key: str | None
    secret_key: str | None


@dataclass(frozen=True)
class SupabaseFreeTierCapacity:
    eligible_organization_ids: tuple[str, ...]
    active_free_project_count: int
    project_limit: int = FREE_PROJECT_LIMIT

    @property
    def remaining_project_slots(self) -> int:
        return max(self.project_limit - self.active_free_project_count, 0)


Transport = Callable[[str, str, dict[str, Any] | None, dict[str, str]], Any]


class SupabaseManagementClient:
    def __init__(
        self,
        access_token: str,
        *,
        base_url: str = SUPABASE_MANAGEMENT_API_URL,
        transport: Transport | None = None,
    ):
        self.access_token = access_token
        self.base_url = base_url.rstrip("/")
        self._transport = transport

    def list_organizations(self) -> list[SupabaseOrganization]:
        payload = self._request_json("GET", "/v1/organizations")
        return [self._parse_organization(item) for item in payload]

    def get_organization(self, slug: str) -> SupabaseOrganization:
        payload = self._request_json("GET", f"/v1/organizations/{slug}")
        return self._parse_organization(payload, slug=slug)

    def list_organization_members(self, slug: str) -> list[SupabaseOrganizationMember]:
        payload = self._request_json("GET", f"/v1/organizations/{slug}/members")
        return [self._parse_organization_member(item) for item in payload]

    def create_organization(self, name: str) -> SupabaseOrganization:
        payload = self._request_json("POST", "/v1/organizations", {"name": name})
        return self._parse_organization(payload)

    def allocate_free_project_organization(
        self,
        *,
        create_name: str | None = None,
    ) -> SupabaseOrganization:
        self.ensure_free_project_capacity()
        return self.choose_or_create_free_organization(create_name=create_name)

    def choose_or_create_free_organization(
        self,
        *,
        create_name: str | None = None,
    ) -> SupabaseOrganization:
        for organization in self.list_organizations():
            detailed = self.get_organization(organization.slug)
            if detailed.plan != FREE_PLAN:
                continue
            members = self.list_organization_members(organization.slug)
            if any(member.is_admin for member in members):
                return detailed

        if not create_name:
            raise SupabaseManagementError(
                "No eligible free Supabase organization was found"
            )

        created = self.create_organization(create_name)
        detailed = self.get_organization(created.slug)
        if detailed.plan != FREE_PLAN:
            raise SupabaseManagementError(
                "Created Supabase organization is not on the free plan"
            )
        return detailed

    def ensure_free_project_capacity(self) -> SupabaseFreeTierCapacity:
        eligible_organizations = self._list_eligible_free_organizations()
        if not eligible_organizations:
            raise SupabaseFreeTierLimitError(
                "no_eligible_organization_capacity",
                "No eligible free Supabase organization is available for project creation",
            )

        eligible_ids = {organization.id for organization in eligible_organizations}
        active_project_count = sum(
            1
            for project in self.list_projects()
            if project.organization_id in eligible_ids
            and project.status.upper() not in NON_COUNTING_PROJECT_STATUSES
        )
        capacity = SupabaseFreeTierCapacity(
            eligible_organization_ids=tuple(
                organization.id for organization in eligible_organizations
            ),
            active_free_project_count=active_project_count,
        )
        if capacity.remaining_project_slots <= 0:
            raise SupabaseFreeTierLimitError(
                "max_free_projects_reached",
                "Supabase free-tier project limit reached for owner/administrator organizations",
            )
        return capacity

    def create_project(self, project: SupabaseProjectCreateRequest) -> SupabaseProject:
        payload = self._request_json(
            "POST",
            "/v1/projects",
            {
                "name": project.name,
                "db_pass": project.db_password,
                "organization_id": project.organization_id,
                "region": project.region,
                "desired_instance_size": project.instance_size,
            },
        )
        return self._parse_project(payload)

    def list_projects(self) -> list[SupabaseProject]:
        payload = self._request_json("GET", "/v1/projects")
        return [self._parse_project(item) for item in payload]

    def get_project(self, ref: str) -> SupabaseProject:
        for project in self.list_projects():
            if project.ref == ref:
                return project
        raise SupabaseManagementError(f"Supabase project '{ref}' was not found")

    def list_project_api_keys(
        self, ref: str, *, reveal: bool = True
    ) -> list[SupabaseApiKey]:
        reveal_value = "true" if reveal else "false"
        payload = self._request_json(
            "GET",
            f"/v1/projects/{ref}/api-keys?reveal={reveal_value}",
        )
        return [self._parse_api_key(item) for item in payload]

    def wait_for_project_ready(
        self,
        ref: str,
        *,
        max_attempts: int = 30,
        poll_interval_seconds: float = 10.0,
        sleep: Callable[[float], None] = time.sleep,
    ) -> SupabaseProject:
        last_project = None
        for attempt in range(max_attempts):
            project = self.get_project(ref)
            last_project = project
            if project.status.upper() in READY_PROJECT_STATUSES:
                return project
            if attempt + 1 < max_attempts:
                sleep(poll_interval_seconds)

        raise SupabaseManagementError(
            f"Supabase project '{ref}' did not reach a ready state; "
            f"last status was {last_project.status if last_project else 'unknown'}"
        )

    def collect_project_credentials(
        self,
        *,
        ref: str,
        database_password: str,
        project: SupabaseProject | None = None,
    ) -> SupabaseProjectCredentials:
        resolved_project = project or self.get_project(ref)
        api_keys = self.list_project_api_keys(ref, reveal=True)
        publishable_key = None
        anon_key = None
        service_role_key = None
        secret_key = None
        for api_key in api_keys:
            normalized_name = api_key.name.strip().lower()
            if normalized_name == "anon":
                anon_key = api_key.key
            elif normalized_name == "publishable":
                publishable_key = api_key.key
            elif normalized_name == "service_role":
                service_role_key = api_key.key
            elif normalized_name == "secret":
                secret_key = api_key.key

        project_ref = resolved_project.ref or ref
        project_url = f"https://{project_ref}.supabase.co"
        database_host = resolved_project.database_host or f"db.{project_ref}.supabase.co"
        return SupabaseProjectCredentials(
            project_ref=project_ref,
            url=project_url,
            api_base_url=f"{project_url}/rest/v1",
            database_host=database_host,
            database_password=database_password,
            publishable_key=publishable_key,
            anon_key=anon_key,
            service_role_key=service_role_key,
            secret_key=secret_key,
        )

    def _list_eligible_free_organizations(self) -> list[SupabaseOrganization]:
        eligible_organizations = []
        for organization in self.list_organizations():
            detailed = self.get_organization(organization.slug)
            if detailed.plan != FREE_PLAN:
                continue
            members = self.list_organization_members(organization.slug)
            if any(member.is_admin for member in members):
                eligible_organizations.append(detailed)
        return eligible_organizations

    def _request_json(
        self, method: str, path: str, payload: dict[str, Any] | None = None
    ) -> Any:
        headers = {
            "Authorization": f"Bearer {self.access_token}",
            "Accept": "application/json",
        }
        if self._transport is not None:
            return self._transport(method, f"{self.base_url}{path}", payload, headers)

        body = None if payload is None else json.dumps(payload).encode("utf-8")
        if body is not None:
            headers["Content-Type"] = "application/json"
        http_request = request.Request(
            f"{self.base_url}{path}",
            data=body,
            headers=headers,
            method=method,
        )
        try:
            with request.urlopen(http_request, timeout=30) as response:
                response_body = response.read().decode("utf-8")
        except error.HTTPError as exc:
            detail = exc.read().decode("utf-8", errors="replace")
            raise SupabaseManagementError(
                f"Supabase Management API {method} {path} failed: "
                f"{exc.code} {detail.strip()}"
            ) from exc
        except error.URLError as exc:
            raise SupabaseManagementError(
                f"Supabase Management API {method} {path} failed: {exc.reason}"
            ) from exc

        if not response_body:
            return None
        return json.loads(response_body)

    @staticmethod
    def _parse_organization(
        payload: dict[str, Any], *, slug: str | None = None
    ) -> SupabaseOrganization:
        organization_id = str(payload["id"])
        organization_slug = str(payload.get("slug") or slug or "")
        if not organization_slug:
            raise SupabaseManagementError("Supabase organization payload missing slug")
        return SupabaseOrganization(
            id=organization_id,
            slug=organization_slug,
            name=str(payload["name"]),
            plan=str(payload["plan"]) if payload.get("plan") is not None else None,
        )

    @staticmethod
    def _parse_organization_member(
        payload: dict[str, Any]
    ) -> SupabaseOrganizationMember:
        return SupabaseOrganizationMember(
            user_id=str(payload["user_id"]),
            user_name=str(payload["user_name"]),
            email=str(payload["email"]),
            role_name=str(payload["role_name"]),
        )

    @staticmethod
    def _parse_project(payload: dict[str, Any]) -> SupabaseProject:
        database = payload.get("database", {})
        return SupabaseProject(
            id=str(payload["id"]),
            organization_id=str(payload["organization_id"]),
            name=str(payload["name"]),
            region=str(payload["region"]),
            status=str(payload["status"]),
            ref=(
                str(payload["ref"])
                if payload.get("ref") is not None
                else None
            ),
            database_host=(
                str(database["host"])
                if isinstance(database, dict) and database.get("host") is not None
                else None
            ),
        )

    @staticmethod
    def _parse_api_key(payload: dict[str, Any]) -> SupabaseApiKey:
        return SupabaseApiKey(
            name=str(payload["name"]),
            key=str(payload["api_key"]),
            key_type=str(payload["type"]),
        )


def build_supabase_orgs_list_command(*, executable: str = "supabase") -> list[str]:
    return [executable, "orgs", "list"]


def build_supabase_org_create_command(
    organization_name: str, *, executable: str = "supabase"
) -> list[str]:
    return [executable, "orgs", "create", organization_name]


def build_supabase_projects_create_command(
    project: SupabaseProjectCreateRequest,
    *,
    executable: str = "supabase",
) -> list[str]:
    return [
        executable,
        "projects",
        "create",
        project.name,
        "--org-id",
        project.organization_id,
        "--db-password",
        project.db_password,
        "--region",
        project.region,
        "--size",
        project.instance_size,
    ]
