import unittest
from pathlib import Path

from queue_store import connect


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
