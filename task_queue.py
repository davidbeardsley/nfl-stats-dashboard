"""Command-line interface for the SQLite task queue."""

from __future__ import annotations

import argparse
import json
from collections.abc import Sequence

from queue_store import connect, create_job, get_job, list_job_runs
from queue_worker import work_once, work_poll


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="SQLite-backed task queue CLI")
    parser.add_argument(
        "--db-path",
        default="task_queue.db",
        help="Path to the SQLite database file",
    )
    subparsers = parser.add_subparsers(dest="command", required=True)

    submit_parser = subparsers.add_parser("submit", help="Enqueue a command job")
    submit_parser.add_argument(
        "argv",
        nargs=argparse.REMAINDER,
        help="Command argv to enqueue; separate with -- to preserve flags",
    )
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
    command_argv = list(args.argv)
    if command_argv[:1] == ["--"]:
        command_argv = command_argv[1:]
    if not command_argv:
        raise SystemExit("submit requires a command argv after --")
    connection = connect(args.db_path)
    try:
        job_id = create_job(
            connection,
            command_argv,
            max_retries=args.max_retries,
            timeout_seconds=args.timeout_seconds,
        )
    finally:
        connection.close()
    return {"job_id": job_id}


def handle_status(args: argparse.Namespace) -> dict[str, object]:
    connection = connect(args.db_path)
    try:
        job = get_job(connection, args.job_id)
    finally:
        connection.close()
    if job is None:
        return {"job_id": args.job_id, "status": "not_found"}
    return job


def handle_history(args: argparse.Namespace) -> dict[str, object]:
    connection = connect(args.db_path)
    try:
        runs = list_job_runs(connection, args.job_id)
    finally:
        connection.close()
    return {"job_id": args.job_id, "runs": runs}


def handle_work(args: argparse.Namespace) -> dict[str, object]:
    if args.once:
        return work_once(args.db_path)
    work_poll(args.db_path, args.poll_interval)
    return {"processed": False}


if __name__ == "__main__":
    raise SystemExit(main())
