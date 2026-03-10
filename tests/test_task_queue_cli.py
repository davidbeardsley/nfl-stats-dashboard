import io
import json
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path

from task_queue import build_parser, main
from queue_store import connect, create_job, get_job


class TaskQueueCliTests(unittest.TestCase):
    def setUp(self) -> None:
        self.db_path = Path("test-task-queue-cli.db")
        self.connections = []
        if self.db_path.exists():
            self.db_path.unlink()

    def tearDown(self) -> None:
        for connection in self.connections:
            connection.close()
        if self.db_path.exists():
            self.db_path.unlink()

    def test_parser_exposes_expected_subcommands(self) -> None:
        parser = build_parser()

        subparser_action = next(
            action for action in parser._actions if action.dest == "command"
        )

        self.assertEqual(
            {"submit", "status", "history", "work"},
            set(subparser_action.choices),
        )

    def test_top_level_help_lists_subcommands(self) -> None:
        parser = build_parser()
        stdout = io.StringIO()

        with self.assertRaises(SystemExit):
            with redirect_stdout(stdout):
                parser.parse_args(["--help"])

        help_output = stdout.getvalue()
        self.assertIn("submit", help_output)
        self.assertIn("status", help_output)
        self.assertIn("history", help_output)
        self.assertIn("work", help_output)

    def test_each_subcommand_has_help_output(self) -> None:
        for subcommand in ("submit", "status", "history", "work"):
            with self.subTest(subcommand=subcommand):
                parser = build_parser()
                stdout = io.StringIO()

                with self.assertRaises(SystemExit):
                    with redirect_stdout(stdout):
                        parser.parse_args([subcommand, "--help"])

                self.assertIn("usage:", stdout.getvalue())

    def test_main_requires_a_subcommand(self) -> None:
        stderr = io.StringIO()

        with self.assertRaises(SystemExit):
            with redirect_stderr(stderr):
                main([])

        self.assertIn("the following arguments are required: command", stderr.getvalue())

    def test_main_prints_json_for_subcommands(self) -> None:
        stdout = io.StringIO()

        with redirect_stdout(stdout):
            exit_code = main(["--db-path", str(self.db_path), "work", "--once"])

        self.assertEqual(0, exit_code)
        self.assertEqual('{"processed": false}\n', stdout.getvalue())

    def test_submit_persists_job_and_prints_job_id_json(self) -> None:
        stdout = io.StringIO()

        with redirect_stdout(stdout):
            exit_code = main(
                [
                    "--db-path",
                    str(self.db_path),
                    "submit",
                    "--max-retries",
                    "2",
                    "--timeout-seconds",
                    "30",
                    "--",
                    "python",
                    "-c",
                    "print('queued')",
                ]
            )

        self.assertEqual(0, exit_code)
        payload = stdout.getvalue().strip()
        self.assertRegex(payload, r'^\{"job_id": \d+\}$')

        connection = connect(self.db_path)
        self.connections.append(connection)
        job = get_job(connection, 1)

        self.assertIsNotNone(job)
        assert job is not None
        self.assertEqual(["python", "-c", "print('queued')"], job["command_argv"])
        self.assertEqual(2, job["max_retries"])
        self.assertEqual(30, job["timeout_seconds"])
        self.assertEqual("queued", job["status"])

    def test_submit_requires_command_payload(self) -> None:
        with self.assertRaises(SystemExit) as error:
            main(
                [
                    "--db-path",
                    str(self.db_path),
                    "submit",
                ]
            )

        self.assertEqual("submit requires a command argv after --", str(error.exception))

    def test_status_returns_current_persisted_job_state(self) -> None:
        connection = connect(self.db_path)
        self.connections.append(connection)
        job_id = create_job(
            connection,
            ["python", "-c", "print('status')"],
            max_retries=4,
            timeout_seconds=25,
        )

        stdout = io.StringIO()
        with redirect_stdout(stdout):
            exit_code = main(
                ["--db-path", str(self.db_path), "status", str(job_id)]
            )

        self.assertEqual(0, exit_code)
        payload = json.loads(stdout.getvalue())
        self.assertEqual(job_id, payload["job_id"])
        self.assertEqual(["python", "-c", "print('status')"], payload["command_argv"])
        self.assertEqual(4, payload["max_retries"])
        self.assertEqual(25, payload["timeout_seconds"])
        self.assertEqual("queued", payload["status"])
        self.assertEqual(0, payload["attempt_count"])
        self.assertIsNone(payload["last_error"])

    def test_history_returns_all_attempts_in_chronological_order(self) -> None:
        connection = connect(self.db_path)
        self.connections.append(connection)
        job_id = create_job(
            connection,
            ["python", "-c", "raise SystemExit(2)"],
            max_retries=1,
            timeout_seconds=10,
        )

        with redirect_stdout(io.StringIO()):
            main(["--db-path", str(self.db_path), "work", "--once"])
        with redirect_stdout(io.StringIO()):
            main(["--db-path", str(self.db_path), "work", "--once"])

        stdout = io.StringIO()
        with redirect_stdout(stdout):
            exit_code = main(
                ["--db-path", str(self.db_path), "history", str(job_id)]
            )

        self.assertEqual(0, exit_code)
        payload = json.loads(stdout.getvalue())
        self.assertEqual(job_id, payload["job_id"])
        self.assertEqual(2, len(payload["runs"]))
        self.assertEqual([1, 2], [run["attempt_number"] for run in payload["runs"]])
        self.assertEqual(
            ["failed", "failed"],
            [run["status"] for run in payload["runs"]],
        )
        self.assertTrue(all("started_at" in run for run in payload["runs"]))
        self.assertTrue(all("finished_at" in run for run in payload["runs"]))
