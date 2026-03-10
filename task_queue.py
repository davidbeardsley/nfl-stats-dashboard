"""Command-line interface for the SQLite task queue."""

from __future__ import annotations

import argparse
import json
from collections.abc import Sequence


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="SQLite-backed task queue CLI")
    subparsers = parser.add_subparsers(dest="command", required=True)

    submit_parser = subparsers.add_parser("submit", help="Enqueue a command job")
    submit_parser.add_argument("argv", nargs="+", help="Command argv to enqueue")
    submit_parser.add_argument(
        "--max-retries",
        type=int,
        default=0,
        help="Maximum retry count for failed jobs",
    )
    submit_parser.add_argument(
        "--timeout-seconds",
        type=int,
        default=60,
        help="Execution timeout in seconds",
    )
    submit_parser.set_defaults(handler=handle_submit)

    status_parser = subparsers.add_parser("status", help="Show current job state")
    status_parser.add_argument("job_id", type=int, help="Job identifier")
    status_parser.set_defaults(handler=handle_status)

    history_parser = subparsers.add_parser("history", help="Show run attempt history")
    history_parser.add_argument("job_id", type=int, help="Job identifier")
    history_parser.set_defaults(handler=handle_history)

    work_parser = subparsers.add_parser("work", help="Process queued jobs")
    work_parser.add_argument(
        "--once",
        action="store_true",
        help="Process at most one job and exit",
    )
    work_parser.add_argument(
        "--poll-interval",
        type=float,
        default=5.0,
        help="Polling interval in seconds when not using --once",
    )
    work_parser.set_defaults(handler=handle_work)

    return parser


def main(argv: Sequence[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    payload = args.handler(args)
    print(json.dumps(payload))
    return 0


def handle_submit(args: argparse.Namespace) -> dict[str, object]:
    return {
        "command": "submit",
        "argv": list(args.argv),
        "max_retries": args.max_retries,
        "timeout_seconds": args.timeout_seconds,
    }


def handle_status(args: argparse.Namespace) -> dict[str, object]:
    return {"command": "status", "job_id": args.job_id}


def handle_history(args: argparse.Namespace) -> dict[str, object]:
    return {"command": "history", "job_id": args.job_id}


def handle_work(args: argparse.Namespace) -> dict[str, object]:
    return {
        "command": "work",
        "once": args.once,
        "poll_interval": args.poll_interval,
    }


if __name__ == "__main__":
    raise SystemExit(main())
