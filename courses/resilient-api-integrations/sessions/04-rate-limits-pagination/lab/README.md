# R04: Service hints and resumable pagination

Read [theory](../theory/README.md) or [offline HTML](../theory/lesson.html). This lab covers R04-A and R04-B. Allow 90 minutes provisionally: 25 for theory, 45 for implementation/debugging and 20 for spoken practice. Personal timing remains unmeasured. See [measurement instructions](../../../MEASUREMENTS.md).

Run from the repository root after the [shared setup](../../../../crash-course-kit/README.md). Use the root Python 3.12 environment:

```bash
uv sync --locked --group integrations
uv run --locked --group integrations pytest -q courses/resilient-api-integrations/sessions/04-rate-limits-pagination/lab/tests --variant starter -m smoke
uv run --locked --group integrations python courses/resilient-api-integrations/sessions/04-rate-limits-pagination/lab/run.py --variant starter
```

Smoke only checks that the scaffold can run. It does not establish that the task is complete. The [learner notebook](walkthrough.ipynb) imports the same selected Python module, displays fictional fixtures and inspects intermediate evidence. No installs or application-code copies belong in notebook cells.

## Extend the reviewed retry owner

Complete `parse_retry_after(value, now=...)` and `collect_pages` in the starter. `call_with_hints` is supplied: it passes your parser into the existing R03 loop. Do not wrap that loop in another retry loop. `common.py` explicitly imports the reviewed R03 solution as a prerequisite checkpoint. It never substitutes a missing candidate solution.

The parser returns None for a missing header, a finite nonnegative delay for unsigned integer seconds or any RFC 9110 HTTP date (an obsolete date without a zone is GMT), and ValueError for blank/malformed/negative/fractional values. A past date becomes zero. Numeric strings over ten digits are rejected. Use wall time for date conversion and monotonic time for the operation budget. Invalid hints stop through the existing typed handoff. Missing hints retain full jitter. Attempt exhaustion stops before a new wait.

## Publish progress and records together

`collect_pages(fetch_page, state_path, scope=..., max_pages=100)` receives decoded page dictionaries with items, next_cursor and snapshot. Create parent directories. Publish one JSON document with version=1, scope, snapshot, next_cursor, complete, records and visited. Scope is a non-secret caller identifier supplied by configuration. It prevents reuse of another caller's file but is not an authorization check. A new file begins before the first page. An existing complete file returns its records without another fetch.

Validate saved state before fetching. Require the same snapshot across pages. Identify records by id. Merge exact duplicates once and reject conflicting content for one id. Treat cursors as opaque. Detect repeated/cyclic cursors and enforce a positive page cap. A failed fetch must leave the last committed page available.

Write a complete temporary document beside the destination, flush/fsync it, then replace the destination atomically. Remove an unpublished temporary file after failure. This is a single-writer process-interruption contract. It does not certify power-loss durability, competing writers or distributed transactions. Local file errors propagate without a network retry.

## Reproduce interruption and resume

The runner commits its first one-record page, injects a failed second fetch, captures saved state and resumes to two records. The untouched starter returns only page one and writes a list instead of resumable state. A repaired runner reports first_outcome=interrupted and a completed two-record document after resume.

Use the pagination tests to change page boundaries, repeat an identical record, change a record for the same ID, change snapshot, corrupt scope and fail atomic replacement. Preserve the original fixtures. Use a new state path for a new snapshot rather than silently resetting progress.

The shared service exposes five fictional initial tickets with cursors independent of page size. A capstone collection can resume with a changed page size under that declared contract. Provider cursors may have other rules. Quota remaining/reset headers are service-specific observations. Local sleeps cannot coordinate other workers using the same credential.

## Verify and explain

```bash
uv run --locked --group integrations pytest -q courses/resilient-api-integrations/sessions/04-rate-limits-pagination/lab/tests --variant starter
uv run --locked --group integrations python courses/resilient-api-integrations/sessions/04-rate-limits-pagination/lab/run.py --variant starter
```

The untouched starter deliberately fails behavior checks. Keep test expectations fixed. After repair, predict and test a changed input, then explain the result aloud. Use [hints](hints.md) after an initial attempt and [reference notes](solution/README.md) last. The answer key is separate from [session prompts](../interview/questions.md).

After Python edits, restart the notebook kernel and run all cells. Confirm the selected path before interpreting output. Supplied checkpoints are cached by resolved file to preserve exception identity. A missing candidate file raises an error and never falls back to a solution.

Tests use fictional data and ephemeral loopback services where stated. They close services after execution. The runner's temporary files are removed on exit. Stop an optional manual simulator with Ctrl+C. Keep study evidence under ignored `.crash-course-artifacts/learner/your-alias/`. Do not publish completed personal measurement files.

Completion requires a passing candidate suite, changed-input evidence, a diagnosed failure and an explanation of the stated limits. Notebook execution alone is insufficient.
