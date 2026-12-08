# R02: Reusable client and declared deadlines

Read [theory](../theory/README.md) or [offline HTML](../theory/lesson.html). This lab covers R02-A and R02-B. Allow 90 minutes provisionally: 25 for theory, 45 for implementation/debugging and 20 for spoken practice. Personal timing remains unmeasured. See [measurement instructions](../../../MEASUREMENTS.md).

Run from the repository root after the [shared setup](../../../../crash-course-kit/README.md). Use the root Python 3.12 environment:

```bash
uv sync --locked --group integrations
uv run --locked --group integrations pytest -q courses/resilient-api-integrations/sessions/02-client-deadlines/lab/tests --variant starter -m smoke
uv run --locked --group integrations python courses/resilient-api-integrations/sessions/02-client-deadlines/lab/run.py --variant starter
```

Smoke only checks that the scaffold can run. It does not establish that the task is complete. The [learner notebook](walkthrough.ipynb) imports the same selected Python module, displays fictional fixtures and inspects intermediate evidence. No installs or application-code copies belong in notebook cells.

## Complete the client boundary

Implement `LegacyClient` in `starter/exercise.py`. Preserve its constructor, context manager, `close`, `get_json` and `get_ticket`. Add the supplied reference's `send_raw` and `request_json` interfaces as needed for your design. The task owns auth, safe destination/header handling, request identity, stable errors, phase limits and response validation.

Use one HTTPX client with Bearer auth, disabled environment proxies and redirects, and finite positive connect/read/write/pool settings. The default phase limits are 2/8/5/2 seconds. The caller owns a finite positive operation budget. Clamp every phase to the remaining time before sending, then reject a response that completes validation at or after the deadline. This synchronous contract does not forcibly cancel a sender or roll back a write.

The ticket contract requires nonblank string id/title and status open or closed. Ignore extra optional fields in the returned canonical ticket. Translate malformed JSON, arrays/null and wrong required types to `common.py`'s LegacyBadResponse. Map transport/status outcomes without exposing bodies, tokens or raw exception messages. Reuse the supplied error classes so callers can catch them consistently.

## Run a phase-timeout experiment

The suite starts an ephemeral loopback server, delays a response by 0.2 seconds and configures a 0.05-second read timeout. Run that physical probe separately:

```bash
uv run --locked --group integrations pytest -q courses/resilient-api-integrations/sessions/02-client-deadlines/lab/tests --variant starter -k physical
```

The injected-clock cases separately prove timeout clamping and rejection of late results. A fake clock cannot prove physical socket behavior, and the physical delay does not prove a strict total deadline. Explain both limits.

The untouched runner receives an auth failure and reports that the candidate did not close the client. The observer closes it afterward to avoid leaking resources. A repaired implementation returns ticket 1, propagates r02-demo and closes its client. Add a wrong required type and an optional extra field in separate scratch cases.

## Preserve the raw sender boundary

`send_raw` returns the response without raising for HTTP status. It applies the owned auth/request-ID headers, same-service path and timeout clamp. R03 will classify the status. Do not put a retry loop here. Invalid destination/configuration fails before network calls. A closed client becomes a stable unavailable error.

## Verify and explain

```bash
uv run --locked --group integrations pytest -q courses/resilient-api-integrations/sessions/02-client-deadlines/lab/tests --variant starter
uv run --locked --group integrations python courses/resilient-api-integrations/sessions/02-client-deadlines/lab/run.py --variant starter
```

The untouched starter deliberately fails behavior checks. Keep test expectations fixed. After repair, predict and test a changed input, then explain the result aloud. Use [hints](hints.md) after an initial attempt and [reference notes](solution/README.md) last. The answer key is separate from [session prompts](../interview/questions.md).

After Python edits, restart the notebook kernel and run all cells. Confirm the selected path before interpreting output. Supplied checkpoints are cached by resolved file to preserve exception identity. A missing candidate file raises an error and never falls back to a solution.

Tests use fictional data and ephemeral loopback services where stated. They close services after execution. The runner's temporary files are removed on exit. Stop an optional manual simulator with Ctrl+C. Keep study evidence under ignored `.crash-course-artifacts/learner/your-alias/`. Do not publish completed personal measurement files.

Completion requires a passing candidate suite, changed-input evidence, a diagnosed failure and an explanation of the stated limits. Notebook execution alone is insufficient.
