## Iteration 1 -- 2026-03-10 13:37:40 -04:00
**Change:** Added a structured infrastructure contract format for `builds/program.md`, plus parser/helpers and unit coverage for machine-readable infrastructure requirements.  **Commit:** c1f1839

## Iteration 2 -- 2026-03-10 13:39:51 -04:00
**Change:** Added a dedicated infrastructure package with contract models, a provider registry, and Supabase registered as the first database provider.  **Commit:** c9c1bdb

## Iteration 3 -- 2026-03-10 13:41:07 -04:00
**Change:** Added a framework-owned infrastructure preflight step that runs before builder sessions and writes a resolved provisioning manifest only when the spec requests a hosted database.  **Commit:** 5804dad

## Iteration 4 -- 2026-03-10 13:42:52 -04:00
**Change:** Added an infrastructure state store and preflight reuse logic so matching ready Supabase bundles are treated as reusable instead of new provisioning requests.  **Commit:** 5eeeb19

## Iteration 5 -- 2026-03-10 13:43:44 -04:00
**Change:** Added fresh-session Supabase bootstrap workspace helpers that always reset local browser auth state and never depend on existing cookies.  **Commit:** 3fe9a82

## Iteration 6 -- 2026-03-10 13:45:10 -04:00
**Change:** Added encrypted local Supabase access-token storage with `SUPABASE_ACCESS_TOKEN` resolution helpers as groundwork for the auth automation flow.  **Commit:** PENDING
