# Autobuilder

Self-contained autonomous code builder. Describe what you want,
it plans the spec, builds iteratively, tests each piece, commits
or reverts, and repeats until done.

## Conventions
- Python 3.13, stdlib + requests unless spec says otherwise
- Every tool is a standalone .py with argparse and --help
- Tests in tests/ using unittest + unittest.mock
- JSON for data interchange
- One tool per file, small and focused
- ASCII-safe output

## Entry point
- python start.py
