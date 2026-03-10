"""Worker loop for executing queued jobs."""

from __future__ import annotations

import json
import subprocess
import time
from typing import Any

from queue_store import connect, utc_now


def work_once(db_path: str) -> dict[str, Any]:
    connection = connect(db_path)
    try:
        job = claim_next_job(connection)
        if job is None:
            return {"processed": False}
        result = execute_job(connection, job)
        return {"processed": True, "job_id": job["job_id"], "status": result["status"]}
    finally:
        connection.close()


def work_poll(db_path: str, poll_interval: float) -> int:
    while True:
        outcome = work_once(db_path)
        if not outcome["processed"]:
            time.sleep(poll_interval)
    return 0


def claim_next_job(connection) -> dict[str, Any] | None:
    with connection:
        row = connection.execute(
            """
            SELECT *
            FROM jobs
            WHERE status = 'queued'
            ORDER BY job_id ASC
            LIMIT 1
            """
        ).fetchone()
        if row is None:
            return None

        started_at = utc_now()
        attempt_number = row["attempt_count"] + 1
        connection.execute(
            """
            UPDATE jobs
            SET status = ?, started_at = ?, updated_at = ?, attempt_count = ?
            WHERE job_id = ?
            """,
            ("running", started_at, started_at, attempt_number, row["job_id"]),
        )
        run_cursor = connection.execute(
            """
            INSERT INTO job_runs (job_id, attempt_number, status, started_at)
            VALUES (?, ?, ?, ?)
            """,
            (row["job_id"], attempt_number, "running", started_at),
        )

    job = dict(row)
    job["command_argv"] = json.loads(job["command_json"])
    job["attempt_number"] = attempt_number
    job["started_at"] = started_at
    job["run_id"] = int(run_cursor.lastrowid)
    return job


def execute_job(connection, job: dict[str, Any]) -> dict[str, Any]:
    try:
        completed = subprocess.run(
            job["command_argv"],
            capture_output=True,
            text=True,
            timeout=job["timeout_seconds"],
            check=False,
        )
        finished_at = utc_now()
        run_status = "succeeded" if completed.returncode == 0 else "failed"
        error = (
            None
            if completed.returncode == 0
            else f"Command exited with code {completed.returncode}"
        )
        exit_code = completed.returncode
        stdout = completed.stdout
        stderr = completed.stderr
    except subprocess.TimeoutExpired as exc:
        finished_at = utc_now()
        run_status = "timed_out"
        error = f"Command timed out after {job['timeout_seconds']} seconds"
        exit_code = None
        stdout = _coerce_output(exc.stdout)
        stderr = _coerce_output(exc.stderr)
    should_retry = run_status != "succeeded" and job["attempt_number"] <= job["max_retries"]
    job_status = "queued" if should_retry else ("succeeded" if run_status == "succeeded" else "failed")

    with connection:
        connection.execute(
            """
            UPDATE jobs
            SET status = ?, finished_at = ?, updated_at = ?, last_exit_code = ?,
                last_error = ?, last_stdout = ?, last_stderr = ?
            WHERE job_id = ?
            """,
            (
                job_status,
                None if should_retry else finished_at,
                finished_at,
                exit_code,
                error,
                stdout,
                stderr,
                job["job_id"],
            ),
        )
        connection.execute(
            """
            UPDATE job_runs
            SET status = ?, finished_at = ?, exit_code = ?, stdout = ?, stderr = ?, error = ?
            WHERE run_id = ?
            """,
            (
                run_status,
                finished_at,
                exit_code,
                stdout,
                stderr,
                error,
                job["run_id"],
            ),
        )

    return {"status": job_status, "run_status": run_status}


def _coerce_output(value: str | bytes | None) -> str | None:
    if value is None or isinstance(value, str):
        return value
    return value.decode()
