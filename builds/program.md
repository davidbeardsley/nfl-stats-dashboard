# SQLite Task Queue CLI
## What to build
Build a small Python 3.13 task queue backed by SQLite for persistence. The queue should store command-based jobs, run them through a worker process, and expose an argparse CLI for submitting jobs, checking current status, and viewing per-job run history. Use only the standard library unless a concrete need appears during implementation.

Define the queue around two SQLite tables: one durable job table for the latest job state and one run-attempt history table for each execution attempt. A submitted job should include the command to run, max retries, timeout seconds, timestamps, and status fields such as `queued`, `running`, `succeeded`, and `failed`. The worker should claim one queued job at a time, execute it with a timeout, record stdout/stderr/exit details for the attempt, and requeue or finalize the job according to the retry policy.

Implement the user-facing tool as a standalone CLI with subcommands such as `submit`, `status`, `history`, and `work`. `submit` should enqueue a command job and print its job id as JSON. `status` should show the current job record. `history` should show all recorded attempts for one job. `work` should process queued jobs in either single-run mode (`--once`) or polling mode with a configurable interval.

## Success criteria
- [x] A SQLite job store exists with schema creation on first use and separate tables for job state and run history.
- [x] Jobs persist enough data to resume after process restarts, including command argv, retry limit, timeout, status, timestamps, and latest error/result summary.
- [x] The CLI exposes `submit`, `status`, `history`, and `work` subcommands via argparse and each subcommand has usable `--help` output.
- [x] `submit` accepts a command payload plus optional retry and timeout settings, writes a queued job, and prints machine-readable JSON containing the new job id.
- [ ] `work --once` claims at most one eligible queued job, marks it running, executes it, and exits after updating the database.
- [ ] Worker execution enforces per-job timeout handling and records timeout failures distinctly from normal non-zero exit failures.
- [ ] Failed jobs are retried until the configured retry limit is exhausted, with each attempt appended to run history.
- [ ] Successful jobs are marked terminal and preserve run metadata needed for later inspection.
- [ ] `status <job_id>` returns the current persisted state for that job, including retry counters and latest run summary.
- [ ] `history <job_id>` returns all attempts for that job in chronological order, including status, started/finished timestamps, exit code, and captured output/error fields.
- [ ] Unit tests cover schema initialization, job submission, worker success path, worker retry path, timeout path, and CLI argument handling.
- [ ] `TOOLS.md` is updated to list the new standalone queue CLI tool.

## Constraints
Use Python 3.13 and prefer the standard library only.

Keep tools small and focused; the user-facing entrypoint must be a standalone `.py` file with argparse and `--help`.

Use JSON for CLI output so the autobuilder can parse job ids and statuses reliably.

Assume a single local worker process for the first version; do not over-design for distributed coordination.

Store commands as JSON argv arrays rather than opaque shell strings so execution can use `subprocess.run(...)` without requiring shell parsing.

Treat timeout and retry behavior as persisted state, not in-memory only, so interrupted workers do not lose queue state.

Tests must use `unittest` and `unittest.mock`.

## Files in scope
- `task_queue.py`
- `queue_store.py`
- `queue_worker.py`
- `tests/test_task_queue_cli.py`
- `tests/test_queue_store.py`
- `tests/test_queue_worker.py`
- `TOOLS.md`

## Test command
python -m unittest discover -s tests -p "test_*.py"

## Notes
Real snippets gathered from this environment:

`argparse.ArgumentParser`
`(prog=None, usage=None, description=None, epilog=None, parents=[], formatter_class=<class 'argparse.HelpFormatter'>, prefix_chars='-', fromfile_prefix_chars=None, argument_default=None, conflict_handler='error', add_help=True, allow_abbrev=True, exit_on_error=True)`

`sqlite3.connect.__doc__`
`Open a connection to the SQLite database file 'database'.`
`You can use ":memory:" to open a database connection to a database that resides in RAM instead of on disk.`
`Parameters 'timeout', 'detect_types', 'isolation_level', 'check_same_thread', 'factory', 'cached_statements' and 'uri' will become keyword-only parameters in Python 3.15.`

`sqlite3.Connection.execute.__doc__`
`Executes an SQL statement.`

`subprocess.run.__doc__`
`Run command with arguments and return a CompletedProcess instance.`
`If timeout is given, and the process takes too long, a TimeoutExpired exception will be raised.`
`The returned instance will have attributes args, returncode, stdout and stderr.`
