"""SQLite-backed persistence layer for task queue jobs."""

from __future__ import annotations

import json
import sqlite3
from datetime import UTC, datetime
from pathlib import Path


SCHEMA_STATEMENTS = (
    """
    CREATE TABLE IF NOT EXISTS jobs (
        job_id INTEGER PRIMARY KEY AUTOINCREMENT,
        command_json TEXT NOT NULL,
        max_retries INTEGER NOT NULL,
        timeout_seconds INTEGER NOT NULL,
        status TEXT NOT NULL,
        created_at TEXT NOT NULL,
        updated_at TEXT NOT NULL,
        started_at TEXT,
        finished_at TEXT,
        attempt_count INTEGER NOT NULL DEFAULT 0,
        last_exit_code INTEGER,
        last_error TEXT,
        last_stdout TEXT,
        last_stderr TEXT
    )
    """,
    """
    CREATE TABLE IF NOT EXISTS job_runs (
        run_id INTEGER PRIMARY KEY AUTOINCREMENT,
        job_id INTEGER NOT NULL,
        attempt_number INTEGER NOT NULL,
        status TEXT NOT NULL,
        started_at TEXT NOT NULL,
        finished_at TEXT,
        exit_code INTEGER,
        stdout TEXT,
        stderr TEXT,
        error TEXT,
        FOREIGN KEY(job_id) REFERENCES jobs(job_id)
    )
    """,
    "CREATE INDEX IF NOT EXISTS idx_jobs_status ON jobs(status)",
    "CREATE INDEX IF NOT EXISTS idx_job_runs_job_id_run_id ON job_runs(job_id, run_id)",
)


def connect(db_path: str | Path) -> sqlite3.Connection:
    """Open a SQLite connection and ensure the task queue schema exists."""
    connection = sqlite3.connect(str(db_path))
    connection.row_factory = sqlite3.Row
    initialize_schema(connection)
    return connection


def initialize_schema(connection: sqlite3.Connection) -> None:
    """Create tables and indexes needed by the task queue."""
    with connection:
        for statement in SCHEMA_STATEMENTS:
            connection.execute(statement)


def create_job(
    connection: sqlite3.Connection,
    command_argv: list[str],
    *,
    max_retries: int,
    timeout_seconds: int,
) -> int:
    """Insert a queued job and return its new identifier."""
    timestamp = utc_now()
    cursor = connection.execute(
        """
        INSERT INTO jobs (
            command_json,
            max_retries,
            timeout_seconds,
            status,
            created_at,
            updated_at
        )
        VALUES (?, ?, ?, ?, ?, ?)
        """,
        (
            json.dumps(command_argv),
            max_retries,
            timeout_seconds,
            "queued",
            timestamp,
            timestamp,
        ),
    )
    connection.commit()
    return int(cursor.lastrowid)


def get_job(connection: sqlite3.Connection, job_id: int) -> dict[str, object] | None:
    """Fetch a job by id using JSON-friendly types."""
    row = connection.execute(
        "SELECT * FROM jobs WHERE job_id = ?",
        (job_id,),
    ).fetchone()
    if row is None:
        return None
    job = dict(row)
    job["command_argv"] = json.loads(job.pop("command_json"))
    return job


def list_job_runs(connection: sqlite3.Connection, job_id: int) -> list[dict[str, object]]:
    """Fetch all run attempts for a job in chronological order."""
    rows = connection.execute(
        """
        SELECT *
        FROM job_runs
        WHERE job_id = ?
        ORDER BY run_id ASC
        """,
        (job_id,),
    ).fetchall()
    return [dict(row) for row in rows]


def utc_now() -> str:
    """Return a timezone-aware UTC timestamp string."""
    return datetime.now(UTC).isoformat()
