# Autobuilder

Self-contained autonomous code builder. Describe what you want,
it plans the spec, builds iteratively, tests each piece, commits
or reverts, and repeats until done.

## Conventions
- Use whatever languages, frameworks, and packages the task requires
- Install dependencies as part of the build (pip install, npm install, etc.)
- Tests appropriate to the stack (unittest, pytest, jest, vitest, etc.)
- JSON for data interchange where applicable
- ASCII-safe output

## Entry point
- python start.py
