#!/usr/bin/env python3
"""Launcher -- restarts run.py when it modifies itself (exit code 42)."""

import subprocess
import sys

RESTART_CODE = 42

while True:
    code = subprocess.call([sys.executable, "run.py"] + sys.argv[1:])
    if code == RESTART_CODE:
        print("\n  Restarting...\n")
        continue
    break

sys.exit(code)
