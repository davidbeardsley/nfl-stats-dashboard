"""SQLite-backed persistence layer for task queue jobs."""

from __future__ import annotations

import sqlite3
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
