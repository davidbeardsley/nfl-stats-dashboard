# Tools

## `task_queue.py`
Standalone SQLite task queue CLI for submitting command jobs, running a local worker, checking current job status, and viewing per-attempt run history.

Example:
`python task_queue.py --db-path task_queue.db submit --max-retries 2 --timeout-seconds 30 -- python -c "print('hello')"`
