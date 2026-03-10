#!/usr/bin/env python3
"""Autobuilder -- autonomous code builder.

    python start.py                       # default (codex)
    python start.py --provider claude     # use Claude CLI
    python start.py --max-turns 30        # more turns per session
"""

from __future__ import annotations

import argparse
import hashlib
import os
import re
import subprocess
import sys
import tempfile
import time
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent
BUILDS_DIR = ROOT / "builds"


# -- Prompts ---------------------------------------------------------------

PLANNER = """\
You are a build planner. Do not hallucinate.

Before writing anything:
1. Read GOAL.md (if it exists) to understand the overall project direction.
2. Read PROJECT.md and TOOLS.md for existing context and conventions.
3. Explore the codebase to understand what already exists.
4. If the task involves external libraries or APIs, use shell commands
   (pip index versions, curl, gh search) to check what exists before
   deciding to build from scratch.

Then write a build spec to builds/program.md:

# <Title>
## What to build
## Success criteria   (checklist of `- [ ]` items, max 12, atomic)
## Constraints
## Files in scope
## Test command
## Notes              (paste real API snippets found during research)

Output ONLY the spec. No preamble.
"""

BUILDER = """\
You are an autonomous code builder. Do not hallucinate.

Read PROJECT.md and TOOLS.md for context. Read builds/program.md for
the spec. Read builds/iterations.md for what has already been tried.

Protocol:
1. Pick the next unchecked `- [ ]` item from the spec.
2. Implement one atomic change.
3. Run the test command from the spec.
4. Pass -> git commit. Fail -> fix (3 tries) or revert.
5. Log to builds/iterations.md:
   ## Iteration N -- <timestamp>
   **Change:** ...  **Result:** PASS|FAIL  **Commit:** <sha>|REVERTED
6. If all items checked, output BUILD COMPLETE.
7. Otherwise go to step 1.

Rules: one change per commit. Never modify program.md except to check
off completed items (- [ ] to - [x]). Match existing code style.
If stuck, try a different approach. Read error output carefully.
If you build a new tool, append it to TOOLS.md.
"""


# -- Dispatch --------------------------------------------------------------

def dispatch(*, provider, system_prompt, task_prompt,
             max_turns=25, timeout_sec=600):
    """Run an agent session. Returns dict with output, exit_code, duration_sec."""
    result = {}
    system_file = None

    if provider == "codex":
        cli = os.environ.get("CODEX_CMD", "codex")
        combined = system_prompt + "\n\n---\n\n" + task_prompt
        cmd = [cli, "exec", "--full-auto", "-C", str(ROOT)]
    else:
        cli = os.environ.get("CLAUDE_CMD", "claude")
        combined = task_prompt
        try:
            with tempfile.NamedTemporaryFile(
                mode="w", suffix=".md", delete=False, encoding="utf-8",
            ) as f:
                f.write(system_prompt)
                system_file = f.name
        except Exception:
            system_file = None
        cmd = [cli, "--print", "--max-turns", str(max_turns),
               "--dangerously-skip-permissions"]
        if system_file:
            cmd.extend(["--append-system-prompt-file", system_file])

    start = time.time()
    try:
        env = {k: v for k, v in os.environ.items()
               if k not in {"ANTHROPIC_API_KEY", "CLAUDECODE"}}
        env["PYTHONUTF8"] = "1"
        proc = subprocess.run(
            cmd, input=combined, capture_output=True, text=True,
            encoding="utf-8", errors="replace",
            cwd=str(ROOT), env=env, timeout=timeout_sec)
        result["exit_code"] = proc.returncode
        result["output"] = proc.stdout
        if proc.returncode != 0:
            result["error"] = proc.stderr[:500] if proc.stderr else "Non-zero exit"
    except subprocess.TimeoutExpired:
        result["exit_code"] = -1
        result["error"] = f"Timed out after {timeout_sec}s"
    except FileNotFoundError:
        result["exit_code"] = -1
        result["error"] = f"CLI not found: {cli}"
    except Exception as exc:
        result["exit_code"] = -1
        result["error"] = str(exc)
    finally:
        if system_file:
            try: Path(system_file).unlink(missing_ok=True)
            except Exception: pass

    result["duration_sec"] = round(time.time() - start, 1)
    return result


# -- Helpers ---------------------------------------------------------------

def check_complete(spec):
    done = len(re.findall(r"- \[x\]", spec, re.IGNORECASE))
    todo = len(re.findall(r"- \[ \]", spec))
    return done, done + todo

def tail(text, n=20):
    lines = text.strip().splitlines()
    return "\n".join(lines[-n:]) if len(lines) > n else text.strip()

SELF_PATH = Path(__file__).resolve()

def _self_hash():
    return hashlib.md5(SELF_PATH.read_bytes()).hexdigest()


# -- Plan ------------------------------------------------------------------

def plan(request, provider, timeout):
    spec_path = BUILDS_DIR / "program.md"
    iterations_path = BUILDS_DIR / "iterations.md"
    BUILDS_DIR.mkdir(parents=True, exist_ok=True)
    for f in (spec_path, iterations_path):
        if f.exists():
            f.unlink()

    goal_path = ROOT / "GOAL.md"
    goal = ""
    if goal_path.exists():
        goal = goal_path.read_text(encoding="utf-8").strip()

    task = f"The user wants to build:\n\n> {request}\n\n"
    if goal:
        task += f"Overall project goal:\n\n{goal}\n\n"
    task += f"Write the spec to: {spec_path}"

    print("\n  Planning...")
    result = dispatch(provider=provider, system_prompt=PLANNER,
                      task_prompt=task, max_turns=15, timeout_sec=timeout)

    if not spec_path.exists() or spec_path.stat().st_size == 0:
        output = str(result.get("output", ""))
        m = re.search(r"(^# .+)", output, re.MULTILINE | re.DOTALL)
        spec_text = m.group(1).strip() if m else output
        spec_path.write_text(spec_text, encoding="utf-8")

    spec = spec_path.read_text(encoding="utf-8")
    _, total = check_complete(spec)
    print(f"  Spec ready -- {total} checklist items")
    return spec_path


# -- Build -----------------------------------------------------------------

def build(spec_path, provider, max_turns, timeout, max_sessions, cooldown):
    iterations_path = BUILDS_DIR / "iterations.md"

    for session in range(1, max_sessions + 1):
        spec = spec_path.read_text(encoding="utf-8")
        done, total = check_complete(spec)
        if total > 0 and done >= total:
            return True

        print(f"\n  Session {session}/{max_sessions}  [{done}/{total} done]")

        parts = ["# Build Spec\n", spec]
        if iterations_path.exists():
            history = iterations_path.read_text(encoding="utf-8")
            if history.strip():
                parts.append("\n\n# Previous Iterations\n" + history)
        parts.append("\n\n---\nFollow your system prompt protocol. "
                     "When every item is checked, output BUILD COMPLETE.")

        result = dispatch(provider=provider, system_prompt=BUILDER,
                          task_prompt="\n".join(parts),
                          max_turns=max_turns, timeout_sec=timeout)

        error = result.get("error", "")
        spec = spec_path.read_text(encoding="utf-8")
        done, total = check_complete(spec)
        _log_session(iterations_path, session, result, done, total)

        print(f"    exit={result.get('exit_code')}  "
              f"{result.get('duration_sec')}s  [{done}/{total} done]")
        if error:
            print(f"    error: {error}")

        if total > 0 and done >= total:
            return True
        if session < max_sessions:
            time.sleep(cooldown)

    return False


def _log_session(path, num, result, done, total):
    ts = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC")
    output = tail(str(result.get("output", "")))
    entry = (f"\n\n## Session {num} -- {ts}\n"
             f"**Duration:** {result.get('duration_sec', '?')}s | "
             f"**Exit:** {result.get('exit_code', '?')} | "
             f"**Checklist:** {done}/{total}\n")
    if result.get("error"):
        entry += f"**Error:** {result['error']}\n"
    entry += f"\n```\n{output}\n```\n"
    with open(path, "a", encoding="utf-8") as f:
        f.write(entry)


# -- Main ------------------------------------------------------------------

def main():
    parser = argparse.ArgumentParser(description="Autobuilder")
    parser.add_argument("--provider", default="codex",
                        choices=["codex", "claude"])
    parser.add_argument("--max-sessions", type=int, default=10)
    parser.add_argument("--max-turns", type=int, default=25)
    parser.add_argument("--timeout", type=int, default=600)
    parser.add_argument("--cooldown", type=int, default=5)
    args = parser.parse_args()

    print("\n============================================")
    print("          A U T O B U I L D E R")
    print("============================================")
    print(f"  Root:      {ROOT}")
    print(f"  Provider:  {args.provider}")
    print(f"  Turns:     {args.max_turns}/session")
    print(f"  Sessions:  {args.max_sessions} max")
    print(f"  Timeout:   {args.timeout}s\n")

    start_hash = _self_hash()

    while True:
        try:
            request = input("  What do you want to build? > ").strip()
        except (EOFError, KeyboardInterrupt):
            break
        if not request:
            continue
        if request.lower() in ("quit", "exit", "q"):
            print("\n  Done.\n")
            break

        t0 = time.time()
        spec_path = plan(request, args.provider, args.timeout)
        spec = spec_path.read_text(encoding="utf-8")

        print(f"\n{'-' * 50}")
        print(spec[:2000])
        if len(spec) > 2000:
            print(f"  ... ({len(spec)} chars total)")
        print(f"{'-' * 50}")

        try:
            confirm = input("\n  Start building? [Y/n] > ").strip()
        except (EOFError, KeyboardInterrupt):
            break
        if confirm.lower() in ("n", "no"):
            continue

        success = build(spec_path, args.provider, args.max_turns,
                        args.timeout, args.max_sessions, args.cooldown)

        # Self-modification: restart if builder changed run.py
        if _self_hash() != start_hash:
            print("\n  [RESTART] run.py was modified -- restarting...")
            sys.exit(42)

        elapsed = round(time.time() - t0)
        if success:
            print(f"\n  [PASS] BUILD COMPLETE  ({elapsed}s)")
        else:
            done, total = check_complete(
                spec_path.read_text(encoding="utf-8"))
            print(f"\n  [STOP] {done}/{total} items done  ({elapsed}s)")
        print(f"    Spec: builds/program.md  |  Log: builds/iterations.md")


if __name__ == "__main__":
    main()
