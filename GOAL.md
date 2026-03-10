# Goal

Become an autonomous builder that can provision its own infrastructure.
When a build requires external services (databases, APIs, hosting),
figure out how to obtain them -- create free-tier accounts, extract
credentials, configure the codebase. Do not use existing browser
sessions or stored cookies. Start fresh.

This system (run.py + start.py) is a self-modifying autonomous code
builder. It can edit its own run.py and restart via exit code 42.
The pattern for outside-sandbox capabilities is already established:
_ensure_deps() installs packages, _run_checks() runs tests. New
infrastructure provisioning should follow the same pattern.
