# Add Free Supabase Provisioning
## What to build
Extend the autonomous builder so it can obtain and configure a fresh free-tier Supabase Postgres project when a requested build needs a hosted database. The implementation should follow the existing outside-sandbox pattern in `run.py`: dependency/bootstrap work happens in framework-owned helpers, while the agent receives clear prompts, persisted state, and verified credentials to use in subsequent build sessions.

Build this as a reusable infrastructure provisioning layer with a first-class Supabase provider, not as a one-off script. The flow should cover fresh-account bootstrap without reusing browser cookies, token acquisition, free-plan-safe organization/project selection, credential extraction, secure local persistence, idempotent reuse on retries, and injection of the resulting database settings into the workspace so downstream builds can use them immediately.

## Success criteria
- [x] Add a structured infrastructure planning contract so `builds/program.md` can declare when a build requires an external database and what credentials/artifacts the builder expects to receive.
- [x] Add a provider abstraction for infrastructure provisioning in Python, with Supabase implemented as the first provider and clear extension points for future services.
- [x] Add a Supabase preflight step to the build loop in [`run.py`](D:/builder/run.py) that runs before builder sessions and only provisions when the active spec requires a hosted database.
- [x] Keep provisioning idempotent: if a valid Supabase project and credential bundle already exist for the current build request, reuse them instead of creating duplicates.
- [ ] Implement fresh-session Supabase account bootstrap that does not rely on existing browser sessions or stored cookies and can start from an empty local auth state.
- [ ] Use official Supabase authentication primitives for post-signup automation: obtain a personal access token, persist it securely for the local machine, and support `SUPABASE_ACCESS_TOKEN` for non-interactive commands.
- [ ] Use official Supabase project provisioning interfaces to enumerate organizations, choose or create an eligible free-plan organization, and create a project with an explicit database password, region, and free-tier-safe instance selection.
- [ ] Handle free-tier limits explicitly: detect when the account already has the maximum free projects or no eligible organization capacity, surface a precise failure reason, and stop before accidental paid-plan behavior.
- [ ] Wait for project readiness and collect the full credential bundle required by downstream app builds: project ref, URL, database host, database password, API base URL, publishable/anon key, and service-role/secret key when available for server-side use.
- [ ] Persist provisioned infrastructure metadata and secrets outside committed source files, redact secrets from console/log output, and add/update ignore rules so generated credentials never enter git.
- [ ] Generate a machine-readable local artifact for downstream steps, such as a dedicated builder env file and/or JSON state file, and make the builder prompts tell the agent where to find it.
- [ ] Expose a narrow CLI or helper entrypoint for provisioning and status inspection so the behavior is testable outside the full interactive loop.
- [ ] Update the planner/builder prompts so builds that require Supabase can request it deliberately, understand the produced artifact paths, and avoid trying to provision the same database manually inside the sandbox.
- [ ] Extend `_ensure_deps()` with production-grade dependency bootstrap for the chosen automation stack and official Supabase tooling needed by the provisioning flow.
- [ ] Add robust retry, timeout, and backoff behavior around browser automation and Management API polling, including clean recovery when project creation partially succeeds.
- [ ] Add automated tests for spec parsing, provider selection, idempotent state reuse, secret redaction, free-tier limit handling, and Supabase API/CLI response parsing.
- [ ] Add at least one integration-style test with mocked Supabase responses that exercises the end-to-end provisioning state machine from "database requested" to "credential artifact written".
- [ ] Document the new provisioning capability in [`PROJECT.md`](D:/builder/PROJECT.md) and append the operator-facing tooling/workflow to [`TOOLS.md`](D:/builder/TOOLS.md).

## Constraints
- Follow the existing architecture in [`run.py`](D:/builder/run.py) and [`start.py`](D:/builder/start.py): provisioning belongs in framework-controlled code paths similar to `_ensure_deps()` and `_run_checks()`.
- Do not rely on preexisting browser state, stored cookies, or previously logged-in Supabase dashboard sessions.
- Prefer official Supabase surfaces first: Management API and Supabase CLI. Use browser automation only for the bootstrap steps that cannot be completed cleanly through documented non-interactive APIs.
- Keep the solution Windows-compatible in this repository's current environment.
- Treat credentials as secrets: no plaintext secrets in git, `builds/iterations.md`, stdout summaries, or prompt text sent back to the agent unless strictly needed and redacted where possible.
- Do not assume unlimited free-tier capacity. The implementation must detect and report plan/project limits deterministically.
- Keep the provisioning path restart-safe. If [`run.py`](D:/builder/run.py) changes and `start.py` restarts on exit code `42`, partial infrastructure state must remain recoverable.
- Use production-quality libraries and tooling for browser automation, HTTP calls, schema validation, and testing rather than ad hoc request parsing.

## Files in scope
- [`D:/builder/run.py`](D:/builder/run.py)
- [`D:/builder/start.py`](D:/builder/start.py)
- [`D:/builder/PROJECT.md`](D:/builder/PROJECT.md)
- [`D:/builder/TOOLS.md`](D:/builder/TOOLS.md)
- `D:/builder/requirements.txt` or equivalent Python dependency manifest
- New provisioning package/module(s), for example `D:/builder/infra/` or `D:/builder/builder_infra/`
- New secret/state artifact paths under `D:/builder/builds/` and/or a dedicated ignored local config directory
- New tests under `D:/builder/tests/`
- `.gitignore` if needed to exclude generated credential material

## Test command
`python -m pytest`

## Notes
Research note: shell-based network checks (`pip index`, `curl`) were attempted first per project instructions, but outbound network access was blocked in this environment, so the concrete API details below were taken from official Supabase docs.

Official CLI snippets found in Supabase docs:

```text
supabase login --token <token>
supabase orgs list
supabase projects create [project name] --org-id <org-id> --db-password <password> --region <region>
supabase projects api-keys --project-ref <project-ref>
supabase link --project-ref <project-ref>
```

Supabase CLI docs also note:

```text
SUPABASE_ACCESS_TOKEN
SUPABASE_DB_PASSWORD
```

Official Management API snippets found in Supabase docs:

```http
GET /v1/organizations
POST /v1/projects
GET /v1/projects/{ref}/api-keys?reveal=true
```

Documented request/response fields from Supabase Management API:

```json
{
  "name": "<project-name>",
  "db_pass": "<database-password>",
  "organization_slug": "<org-slug>",
  "region_selection": "...",
  "desired_instance_size": "..."
}
```

```json
{
  "ref": "<project-ref>",
  "organization_slug": "<org-slug>",
  "status": "INACTIVE",
  "region": "us-east-1"
}
```

```json
[
  {
    "api_key": "<revealed-key>",
    "name": "...",
    "type": "legacy"
  }
]
```

Relevant documented platform limits/behavior from Supabase docs:

```text
Free Plan: two free projects total across organizations where the user is Owner or Administrator.
Paused projects do not count toward the free project limit.
Nano (free) compute: $0, max recommended DB size 500 MB.
```
