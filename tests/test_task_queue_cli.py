import io
import unittest
from contextlib import redirect_stdout

from task_queue import build_parser, main


class TaskQueueCliTests(unittest.TestCase):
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

    def test_main_prints_json_for_subcommands(self) -> None:
        stdout = io.StringIO()

        with redirect_stdout(stdout):
            exit_code = main(["work", "--once"])

        self.assertEqual(0, exit_code)
        self.assertIn('"command": "work"', stdout.getvalue())
