import subprocess
import unittest
from pathlib import Path
from subprocess import CompletedProcess
from unittest import mock

from queue_store import connect, create_job, get_job, list_job_runs
from queue_worker import work_once


class QueueWorkerTests(unittest.TestCase):
    def setUp(self) -> None:
        self.db_path = Path("test-queue-worker.db")
        self.connections = []
        if self.db_path.exists():
            self.db_path.unlink()

    def tearDown(self) -> None:
        for connection in self.connections:
            connection.close()
        if self.db_path.exists():
            self.db_path.unlink()

    def test_work_once_claims_and_executes_single_queued_job(self) -> None:
        connection = connect(self.db_path)
        self.connections.append(connection)
        job_id = create_job(
            connection,
            ["python", "-c", "print('done')"],
            max_retries=0,
            timeout_seconds=15,
        )

        with mock.patch("queue_worker.subprocess.run") as run_mock:
            run_mock.return_value = CompletedProcess(
                args=["python", "-c", "print('done')"],
                returncode=0,
                stdout="done\n",
                stderr="",
            )

            result = work_once(str(self.db_path))

        self.assertEqual(
            {"processed": True, "job_id": job_id, "status": "succeeded"},
            result,
        )
        run_mock.assert_called_once_with(
            ["python", "-c", "print('done')"],
            capture_output=True,
            text=True,
            timeout=15,
            check=False,
        )

        job = get_job(connection, job_id)
        self.assertIsNotNone(job)
        assert job is not None
        self.assertEqual("succeeded", job["status"])
        self.assertEqual(1, job["attempt_count"])
        self.assertIsNotNone(job["started_at"])
        self.assertIsNotNone(job["finished_at"])
        self.assertEqual(0, job["last_exit_code"])
        self.assertEqual("done\n", job["last_stdout"])
        self.assertEqual("", job["last_stderr"])

        runs = list_job_runs(connection, job_id)
        self.assertEqual(1, len(runs))
        self.assertEqual("succeeded", runs[0]["status"])
        self.assertEqual(0, runs[0]["exit_code"])
        self.assertEqual("done\n", runs[0]["stdout"])
        self.assertEqual("", runs[0]["stderr"])
        self.assertIsNotNone(runs[0]["started_at"])
        self.assertIsNotNone(runs[0]["finished_at"])

    def test_work_once_records_timeout_failures_distinctly(self) -> None:
        connection = connect(self.db_path)
        self.connections.append(connection)
        job_id = create_job(
            connection,
            ["python", "-c", "import time; time.sleep(10)"],
            max_retries=0,
            timeout_seconds=2,
        )

        with mock.patch("queue_worker.subprocess.run") as run_mock:
            run_mock.side_effect = subprocess.TimeoutExpired(
                cmd=["python", "-c", "import time; time.sleep(10)"],
                timeout=2,
                output="partial stdout",
                stderr="partial stderr",
            )

            result = work_once(str(self.db_path))

        self.assertEqual(
            {"processed": True, "job_id": job_id, "status": "failed"},
            result,
        )
        job = get_job(connection, job_id)
        self.assertIsNotNone(job)
        assert job is not None
        self.assertEqual("failed", job["status"])
        self.assertIsNone(job["last_exit_code"])
        self.assertEqual("partial stdout", job["last_stdout"])
        self.assertEqual("partial stderr", job["last_stderr"])
        self.assertEqual("Command timed out after 2 seconds", job["last_error"])

        run_row = connection.execute(
            "SELECT status, exit_code FROM job_runs WHERE job_id = ?",
            (job_id,),
        ).fetchone()
        self.assertIsNotNone(run_row)
        assert run_row is not None
        self.assertEqual("timed_out", run_row["status"])
        self.assertIsNone(run_row["exit_code"])

    def test_work_once_requeues_until_retry_limit_is_exhausted(self) -> None:
        connection = connect(self.db_path)
        self.connections.append(connection)
        job_id = create_job(
            connection,
            ["python", "-c", "raise SystemExit(3)"],
            max_retries=1,
            timeout_seconds=5,
        )

        with mock.patch("queue_worker.subprocess.run") as run_mock:
            run_mock.side_effect = [
                CompletedProcess(
                    args=["python", "-c", "raise SystemExit(3)"],
                    returncode=3,
                    stdout="",
                    stderr="first attempt",
                ),
                CompletedProcess(
                    args=["python", "-c", "raise SystemExit(3)"],
                    returncode=3,
                    stdout="",
                    stderr="second attempt",
                ),
            ]

            first_result = work_once(str(self.db_path))
            second_result = work_once(str(self.db_path))

        self.assertEqual(
            {"processed": True, "job_id": job_id, "status": "queued"},
            first_result,
        )
        self.assertEqual(
            {"processed": True, "job_id": job_id, "status": "failed"},
            second_result,
        )

        job = get_job(connection, job_id)
        self.assertIsNotNone(job)
        assert job is not None
        self.assertEqual("failed", job["status"])
        self.assertEqual(2, job["attempt_count"])
        self.assertEqual(3, job["last_exit_code"])
        self.assertEqual("second attempt", job["last_stderr"])

        run_rows = connection.execute(
            "SELECT attempt_number, status, stderr FROM job_runs WHERE job_id = ? ORDER BY run_id",
            (job_id,),
        ).fetchall()
        self.assertEqual(
            [
                (1, "failed", "first attempt"),
                (2, "failed", "second attempt"),
            ],
            [(row["attempt_number"], row["status"], row["stderr"]) for row in run_rows],
        )
