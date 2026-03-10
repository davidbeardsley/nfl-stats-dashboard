#!/usr/bin/env python3
"""Autobuilder -- autonomous code builder.

    python start.py                       # default (codex)
    python start.py --provider claude     # use Claude CLI
    python start.py --max-turns 30        # more turns per session
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import subprocess
import sys
import tempfile
import time
from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent
BUILDS_DIR = ROOT / "builds"
CLAUDE_CMD = r"C:\Users\david\AppData\Roaming\npm\claude.cmd"
CODEX_CMD = r"C:\Users\david\AppData\Roaming\npm\codex.cmd"


@dataclass(frozen=True)
class InfrastructureService:
    name: str
    service_type: str
    provider: str
    required: bool
    artifacts: tuple[str, ...] = ()
    credentials: tuple[str, ...] = ()
    config: dict[str, Any] = field(default_factory=dict)


@dataclass(frozen=True)
class InfrastructurePlan:
    services: tuple[InfrastructureService, ...] = ()

    @property
    def requires_hosted_database(self) -> bool:
        return any(
            service.required and service.service_type == "database"
            for service in self.services
        )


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

Aim for production quality. Pick the best libraries and frameworks for
the job -- not the easiest or most minimal. If the user says "build X",
plan the version of X that a professional developer would ship, not a
toy demo. Be ambitious in scope and use real tools (e.g. React not
vanilla DOM, proper charting libraries not canvas hacks, TypeScript
not plain JS). The checklist should be thorough.

Then write a build spec to builds/program.md:

# <Title>
## What to build
## Infrastructure    (JSON code block; use {"services": []} when nothing external is needed)
## Success criteria   (checklist of `- [ ]` items, as many as needed, atomic)
## Constraints
## Files in scope
## Test command
## Notes              (paste real API snippets found during research)

Infrastructure contract rules:
- The `## Infrastructure` section must be valid JSON inside a fenced `json` block.
- Use a top-level object with a `services` array.
- Each service must include `name`, `type`, `provider`, and `required`.
- For hosted databases, include `artifacts` and `credentials` arrays describing
  exactly what the builder should receive from framework-managed provisioning.
- Keep values machine-readable and concrete; do not use prose-only placeholders.

Output ONLY the spec. No preamble.
"""

BUILDER = """\
You are an autonomous code builder. Do not hallucinate.

Read PROJECT.md and TOOLS.md for context. Read builds/program.md for
the spec. Read builds/iterations.md for what has already been tried.

Protocol:
1. Pick the next unchecked `- [ ]` item from the spec.
2. Implement one atomic change.
3. Git commit the change immediately. Do NOT run the test command --
   the framework runs tests between sessions and writes results to
   builds/check_output.txt. Read that file to see what failed.
4. Log to builds/iterations.md:
   ## Iteration N -- <timestamp>
   **Change:** ...  **Commit:** <sha>
5. If all items checked, output BUILD COMPLETE.
6. Otherwise go to step 1.

If builds/check_output.txt shows failures, fix them before adding
new features. Treat fixing test/build/lint errors as the current
iteration's work.

Dependency installation: Do NOT run `npm install`, `pip install`, or
any package manager install commands. The framework handles all of
that outside your environment.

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
        cli = CODEX_CMD
        combined = system_prompt + "\n\n---\n\n" + task_prompt
        cmd = [cli, "exec", "--full-auto", "-C", str(ROOT)]
    else:
        cli = CLAUDE_CMD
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


def parse_infrastructure_plan(spec: str) -> InfrastructurePlan:
    """Parse the structured infrastructure contract from builds/program.md."""
    match = re.search(
        r"^## Infrastructure\s*\n```json\s*\n(.*?)\n```",
        spec,
        re.MULTILINE | re.DOTALL,
    )
    if not match:
        return InfrastructurePlan()

    payload = json.loads(match.group(1))
    services = payload.get("services", [])
    if not isinstance(services, list):
        raise ValueError("Infrastructure contract must contain a services array")

    parsed_services = []
    for index, service in enumerate(services, start=1):
        if not isinstance(service, dict):
            raise ValueError(f"Infrastructure service #{index} must be an object")

        missing = [
            key for key in ("name", "type", "provider", "required")
            if key not in service
        ]
        if missing:
            missing_keys = ", ".join(missing)
            raise ValueError(
                f"Infrastructure service #{index} missing required keys: "
                f"{missing_keys}"
            )

        artifacts = service.get("artifacts", [])
        credentials = service.get("credentials", [])
        if not isinstance(artifacts, list) or not all(
            isinstance(item, str) for item in artifacts
        ):
            raise ValueError(
                f"Infrastructure service #{index} artifacts must be a string array"
            )
        if not isinstance(credentials, list) or not all(
            isinstance(item, str) for item in credentials
        ):
            raise ValueError(
                f"Infrastructure service #{index} credentials must be a string array"
            )

        parsed_services.append(
            InfrastructureService(
                name=str(service["name"]),
                service_type=str(service["type"]),
                provider=str(service["provider"]),
                required=bool(service["required"]),
                artifacts=tuple(artifacts),
                credentials=tuple(credentials),
                config={
                    key: value
                    for key, value in service.items()
                    if key not in {
                        "name",
                        "type",
                        "provider",
                        "required",
                        "artifacts",
                        "credentials",
                    }
                },
            )
        )

    return InfrastructurePlan(services=tuple(parsed_services))

def tail(text, n=20):
    lines = text.strip().splitlines()
    return "\n".join(lines[-n:]) if len(lines) > n else text.strip()

SELF_PATH = Path(__file__).resolve()

def _self_hash():
    return hashlib.md5(SELF_PATH.read_bytes()).hexdigest()

def _ensure_deps():
    """Install dependencies from manifest files (runs outside sandbox)."""
    pkg = ROOT / "package.json"
    req = ROOT / "requirements.txt"
    if pkg.exists() and not (ROOT / "node_modules").exists():
        print("    [deps] npm install ...")
        subprocess.run(["npm.cmd", "install"], cwd=str(ROOT),
                       capture_output=True, timeout=120)
    if req.exists():
        print("    [deps] pip install -r requirements.txt ...")
        subprocess.run([sys.executable, "-m", "pip", "install", "-r",
                        str(req)], cwd=str(ROOT),
                       capture_output=True, timeout=120)

def _run_checks(spec):
    """Run test command outside sandbox, write results for builder to read."""
    m = re.search(r"## Test command\s*\n`([^`]+)`", spec)
    if not m:
        return
    cmd = m.group(1)
    out_path = BUILDS_DIR / "check_output.txt"
    print(f"    [check] {cmd}")
    try:
        proc = subprocess.run(
            cmd, shell=True, cwd=str(ROOT), capture_output=True,
            text=True, encoding="utf-8", errors="replace", timeout=180)
        result = proc.stdout + "\n" + proc.stderr
        status = "PASS" if proc.returncode == 0 else "FAIL"
    except subprocess.TimeoutExpired:
        result = "Timed out after 180s"
        status = "FAIL"
    out_path.write_text(f"Status: {status}\n\n{result[-3000:]}", encoding="utf-8")
    print(f"    [check] {status}")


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
        _ensure_deps()
        _run_checks(spec)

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
    parser.add_argument("--max-sessions", type=int, default=20)
    parser.add_argument("--max-turns", type=int, default=50)
    parser.add_argument("--timeout", type=int, default=1200)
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
