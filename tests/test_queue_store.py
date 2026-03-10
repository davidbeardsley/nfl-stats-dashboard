import unittest
from pathlib import Path

from queue_store import connect, create_job, get_job


class QueueStoreSchemaTests(unittest.TestCase):
    def setUp(self) -> None:
        self.db_path = Path("test-queue-store.db")
        self.connections = []
        if self.db_path.exists():
            self.db_path.unlink()

    def tearDown(self) -> None:
        for connection in self.connections:
            connection.close()
        if self.db_path.exists():
            self.db_path.unlink()

    def test_connect_initializes_job_and_run_tables(self) -> None:
        connection = connect(self.db_path)
        self.connections.append(connection)

        tables = {
            row["name"]
            for row in connection.execute(
                """
                SELECT name
                FROM sqlite_master
                WHERE type = 'table' AND name NOT LIKE 'sqlite_%'
                """
            )
        }

        self.assertEqual({"jobs", "job_runs"}, tables)

    def test_connect_is_idempotent_for_existing_database(self) -> None:
        first_connection = connect(self.db_path)
        first_connection.close()

        second_connection = connect(self.db_path)
        self.connections.append(second_connection)

        indexes = {
            row["name"]
            for row in second_connection.execute(
                """
                SELECT name
                FROM sqlite_master
                WHERE type = 'index' AND name NOT LIKE 'sqlite_%'
                """
            )
        }

        self.assertEqual(
            {"idx_jobs_status", "idx_job_runs_job_id_run_id"},
            indexes,
        )

    def test_create_job_persists_required_job_fields(self) -> None:
        connection = connect(self.db_path)
        self.connections.append(connection)

        job_id = create_job(
            connection,
            ["python", "-c", "print('hello')"],
            max_retries=3,
            timeout_seconds=45,
        )

        job = get_job(connection, job_id)

        self.assertIsNotNone(job)
        assert job is not None
        self.assertEqual(job_id, job["job_id"])
        self.assertEqual(["python", "-c", "print('hello')"], job["command_argv"])
        self.assertEqual(3, job["max_retries"])
        self.assertEqual(45, job["timeout_seconds"])
        self.assertEqual("queued", job["status"])
        self.assertEqual(0, job["attempt_count"])
        self.assertIsNotNone(job["created_at"])
        self.assertIsNotNone(job["updated_at"])
        self.assertIsNone(job["started_at"])
        self.assertIsNone(job["finished_at"])
        self.assertIsNone(job["last_exit_code"])
        self.assertIsNone(job["last_error"])
        self.assertIsNone(job["last_stdout"])
        self.assertIsNone(job["last_stderr"])
