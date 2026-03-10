from builder_infra.supabase_management import (
    FREE_INSTANCE_SIZE,
    FREE_PLAN,
    SupabaseFreeTierLimitError,
    SupabaseManagementClient,
    SupabaseManagementError,
    SupabaseProjectCreateRequest,
    build_supabase_org_create_command,
    build_supabase_orgs_list_command,
    build_supabase_projects_create_command,
)


def test_choose_or_create_free_organization_prefers_existing_admin_org():
    calls = []

    def transport(method, url, payload, headers):
        calls.append((method, url, payload, headers["Authorization"]))
        if url.endswith("/v1/organizations"):
            return [
                {"id": "org-pro", "slug": "paid-org", "name": "Paid Org"},
                {"id": "org-free", "slug": "free-org", "name": "Free Org"},
            ]
        if url.endswith("/v1/organizations/paid-org"):
            return {
                "id": "org-pro",
                "slug": "paid-org",
                "name": "Paid Org",
                "plan": "pro",
            }
        if url.endswith("/v1/organizations/free-org"):
            return {
                "id": "org-free",
                "slug": "free-org",
                "name": "Free Org",
                "plan": FREE_PLAN,
            }
        if url.endswith("/v1/organizations/free-org/members"):
            return [
                {
                    "user_id": "user-1",
                    "user_name": "Builder",
                    "email": "builder@example.com",
                    "role_name": "Administrator",
                }
            ]
        raise AssertionError(f"Unexpected request: {method} {url}")

    client = SupabaseManagementClient("token-123", transport=transport)

    organization = client.choose_or_create_free_organization()

    assert organization.id == "org-free"
    assert organization.slug == "free-org"
    assert any(
        call[0] == "GET" and call[1].endswith("/v1/organizations/free-org/members")
        for call in calls
    )


def test_choose_or_create_free_organization_creates_when_none_are_eligible():
    calls = []

    def transport(method, url, payload, headers):
        calls.append((method, url, payload))
        if method == "GET" and url.endswith("/v1/organizations"):
            return []
        if method == "POST" and url.endswith("/v1/organizations"):
            return {"id": "org-new", "slug": "builder-org", "name": "Builder Org"}
        if method == "GET" and url.endswith("/v1/organizations/builder-org"):
            return {
                "id": "org-new",
                "slug": "builder-org",
                "name": "Builder Org",
                "plan": FREE_PLAN,
            }
        raise AssertionError(f"Unexpected request: {method} {url}")

    client = SupabaseManagementClient("token-123", transport=transport)

    organization = client.choose_or_create_free_organization(create_name="Builder Org")

    assert organization.id == "org-new"
    assert calls[1] == ("POST", "https://api.supabase.com/v1/organizations", {"name": "Builder Org"})


def test_choose_or_create_free_organization_raises_without_capacity_or_name():
    client = SupabaseManagementClient(
        "token-123",
        transport=lambda method, url, payload, headers: [],
    )

    try:
        client.choose_or_create_free_organization()
    except SupabaseManagementError as exc:
        assert "No eligible free Supabase organization" in str(exc)
    else:
        raise AssertionError("Expected missing organization capacity to fail")


def test_ensure_free_project_capacity_rejects_accounts_at_limit():
    def transport(method, url, payload, headers):
        if method == "GET" and url.endswith("/v1/organizations"):
            return [{"id": "org-free", "slug": "free-org", "name": "Free Org"}]
        if method == "GET" and url.endswith("/v1/organizations/free-org"):
            return {
                "id": "org-free",
                "slug": "free-org",
                "name": "Free Org",
                "plan": FREE_PLAN,
            }
        if method == "GET" and url.endswith("/v1/organizations/free-org/members"):
            return [
                {
                    "user_id": "user-1",
                    "user_name": "Builder",
                    "email": "builder@example.com",
                    "role_name": "Owner",
                }
            ]
        if method == "GET" and url.endswith("/v1/projects"):
            return [
                {
                    "id": "project-1",
                    "organization_id": "org-free",
                    "name": "db-1",
                    "region": "us-east-1",
                    "status": "ACTIVE_HEALTHY",
                    "ref": "ref-1",
                },
                {
                    "id": "project-2",
                    "organization_id": "org-free",
                    "name": "db-2",
                    "region": "us-east-1",
                    "status": "ACTIVE_HEALTHY",
                    "ref": "ref-2",
                },
            ]
        raise AssertionError(f"Unexpected request: {method} {url}")

    client = SupabaseManagementClient("token-123", transport=transport)

    try:
        client.ensure_free_project_capacity()
    except SupabaseFreeTierLimitError as exc:
        assert exc.reason == "max_free_projects_reached"
    else:
        raise AssertionError("Expected free-tier project limit failure")


def test_ensure_free_project_capacity_rejects_missing_eligible_orgs():
    def transport(method, url, payload, headers):
        if method == "GET" and url.endswith("/v1/organizations"):
            return [{"id": "org-paid", "slug": "paid-org", "name": "Paid Org"}]
        if method == "GET" and url.endswith("/v1/organizations/paid-org"):
            return {
                "id": "org-paid",
                "slug": "paid-org",
                "name": "Paid Org",
                "plan": "pro",
            }
        raise AssertionError(f"Unexpected request: {method} {url}")

    client = SupabaseManagementClient("token-123", transport=transport)

    try:
        client.ensure_free_project_capacity()
    except SupabaseFreeTierLimitError as exc:
        assert exc.reason == "no_eligible_organization_capacity"
    else:
        raise AssertionError("Expected eligible organization capacity failure")


def test_allocate_free_project_organization_skips_non_counting_projects():
    def transport(method, url, payload, headers):
        if method == "GET" and url.endswith("/v1/organizations"):
            return [{"id": "org-free", "slug": "free-org", "name": "Free Org"}]
        if method == "GET" and url.endswith("/v1/organizations/free-org"):
            return {
                "id": "org-free",
                "slug": "free-org",
                "name": "Free Org",
                "plan": FREE_PLAN,
            }
        if method == "GET" and url.endswith("/v1/organizations/free-org/members"):
            return [
                {
                    "user_id": "user-1",
                    "user_name": "Builder",
                    "email": "builder@example.com",
                    "role_name": "Administrator",
                }
            ]
        if method == "GET" and url.endswith("/v1/projects"):
            return [
                {
                    "id": "project-1",
                    "organization_id": "org-free",
                    "name": "db-1",
                    "region": "us-east-1",
                    "status": "INACTIVE",
                    "ref": "ref-1",
                }
            ]
        raise AssertionError(f"Unexpected request: {method} {url}")

    client = SupabaseManagementClient("token-123", transport=transport)

    organization = client.allocate_free_project_organization()

    assert organization.id == "org-free"


def test_create_project_uses_explicit_free_tier_parameters():
    calls = []

    def transport(method, url, payload, headers):
        calls.append((method, url, payload))
        return {
            "id": "project-id",
            "organization_id": "org-123",
            "name": "builder-db",
            "region": "us-east-1",
            "status": "INACTIVE",
            "ref": "abcd1234",
        }

    client = SupabaseManagementClient("token-123", transport=transport)

    project = client.create_project(
        SupabaseProjectCreateRequest(
            name="builder-db",
            organization_id="org-123",
            db_password="db-pass",
            region="us-east-1",
        )
    )

    assert project.ref == "abcd1234"
    assert calls == [
        (
            "POST",
            "https://api.supabase.com/v1/projects",
            {
                "name": "builder-db",
                "db_pass": "db-pass",
                "organization_id": "org-123",
                "region": "us-east-1",
                "desired_instance_size": FREE_INSTANCE_SIZE,
            },
        )
    ]


def test_wait_for_project_ready_polls_until_active_healthy():
    responses = [
        [
            {
                "id": "project-id",
                "organization_id": "org-123",
                "name": "builder-db",
                "region": "us-east-1",
                "status": "INACTIVE",
                "ref": "abcd1234",
            }
        ],
        [
            {
                "id": "project-id",
                "organization_id": "org-123",
                "name": "builder-db",
                "region": "us-east-1",
                "status": "ACTIVE_HEALTHY",
                "ref": "abcd1234",
                "database": {"host": "db.abcd1234.supabase.co"},
            }
        ],
    ]
    sleeps = []

    def transport(method, url, payload, headers):
        assert method == "GET"
        assert url == "https://api.supabase.com/v1/projects"
        return responses.pop(0)

    client = SupabaseManagementClient("token-123", transport=transport)

    project = client.wait_for_project_ready(
        "abcd1234",
        max_attempts=2,
        poll_interval_seconds=0.5,
        sleep=sleeps.append,
    )

    assert project.status == "ACTIVE_HEALTHY"
    assert project.database_host == "db.abcd1234.supabase.co"
    assert sleeps == [0.5]


def test_collect_project_credentials_extracts_hosts_urls_and_keys():
    def transport(method, url, payload, headers):
        if method == "GET" and url == "https://api.supabase.com/v1/projects":
            return [
                {
                    "id": "project-id",
                    "organization_id": "org-123",
                    "name": "builder-db",
                    "region": "us-east-1",
                    "status": "ACTIVE_HEALTHY",
                    "ref": "abcd1234",
                    "database": {"host": "db.abcd1234.supabase.co"},
                }
            ]
        if (
            method == "GET"
            and url
            == "https://api.supabase.com/v1/projects/abcd1234/api-keys?reveal=true"
        ):
            return [
                {"name": "anon", "api_key": "anon-key", "type": "legacy"},
                {
                    "name": "service_role",
                    "api_key": "service-role-key",
                    "type": "legacy",
                },
                {
                    "name": "publishable",
                    "api_key": "publishable-key",
                    "type": "public",
                },
                {"name": "secret", "api_key": "secret-key", "type": "secret"},
            ]
        raise AssertionError(f"Unexpected request: {method} {url}")

    client = SupabaseManagementClient("token-123", transport=transport)

    credentials = client.collect_project_credentials(
        ref="abcd1234",
        database_password="db-pass",
    )

    assert credentials.project_ref == "abcd1234"
    assert credentials.url == "https://abcd1234.supabase.co"
    assert credentials.api_base_url == "https://abcd1234.supabase.co/rest/v1"
    assert credentials.database_host == "db.abcd1234.supabase.co"
    assert credentials.database_password == "db-pass"
    assert credentials.anon_key == "anon-key"
    assert credentials.publishable_key == "publishable-key"
    assert credentials.service_role_key == "service-role-key"
    assert credentials.secret_key == "secret-key"


def test_cli_commands_match_official_supabase_interfaces():
    project = SupabaseProjectCreateRequest(
        name="builder-db",
        organization_id="org-123",
        db_password="db-pass",
        region="us-east-1",
    )

    assert build_supabase_orgs_list_command() == ["supabase", "orgs", "list"]
    assert build_supabase_org_create_command("Builder Org") == [
        "supabase",
        "orgs",
        "create",
        "Builder Org",
    ]
    assert build_supabase_projects_create_command(project) == [
        "supabase",
        "projects",
        "create",
        "builder-db",
        "--org-id",
        "org-123",
        "--db-password",
        "db-pass",
        "--region",
        "us-east-1",
        "--size",
        FREE_INSTANCE_SIZE,
    ]
