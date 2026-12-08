# R05: Supported writes and bounded diagnostics

Read [theory](../theory/README.md) or [offline HTML](../theory/lesson.html). This lab covers R05-A and R05-B. Allow 90 minutes provisionally: 25 for theory, 45 for implementation/debugging and 20 for spoken practice. Personal timing remains unmeasured. See [measurement instructions](../../../MEASUREMENTS.md).

Run from the repository root after the [shared setup](../../../../crash-course-kit/README.md). Use the root Python 3.12 environment:

```bash
uv sync --locked --group integrations
uv run --locked --group integrations pytest -q courses/resilient-api-integrations/sessions/05-writes-diagnostics/lab/tests --variant starter -m smoke
uv run --locked --group integrations python courses/resilient-api-integrations/sessions/05-writes-diagnostics/lab/run.py --variant starter
```

Smoke only checks that the scaffold can run. It does not establish that the task is complete. The [learner notebook](walkthrough.ipynb) imports the same selected Python module, displays fictional fixtures and inspects intermediate evidence. No installs or application-code copies belong in notebook cells.

## Declare the operation before sending it

Complete `write_contract`, `event_record` and `final_error`. The supplied R03 loop remains the retry owner. A write title must be a nonempty string up to 120 characters. An optional key must contain 1 through 128 ASCII letters, digits, underscore or hyphen. Mark replay_safe only when supported is exactly True and a valid key exists. Send the same key and payload on every attempt. Never generate a fresh key inside the retry loop.

The simulator recognizes a key within authenticated principal, method and route. Same key/payload returns the stored result. Changed payload with the same key returns 409. Disabling support or omitting the key means a post-commit timeout must stop after one call. Process restart loses all in-memory key records. This exercise does not prove durable exactly-once execution.

## Emit approved fields only

Construct events from an allowlist. Keep kind, service, method, route template, request_id, status, attempt, delay, duration, category and outcome. Accept numeric quota_remaining/quota_reset only under the declared bounded service format. Required invalid values become safe defaults as defined in the tests. Unknown fields are discarded.

Use /tickets or /tickets/{id}, never a raw URL. Do not retain Authorization, token, key, title, body or exception text. A syntactically valid identifier must still be chosen as a non-secret value. The exercise cannot detect sensitive text that an operator disguises as a valid request ID.

Map final retry-owner errors to the supplied stable LegacyError classes. Preserve attempts, known status and request ID. Unsafe replay becomes UnsafeWrite, exhausted budget becomes LegacyBudgetExceeded, bad hints become LegacyRateLimited, selected timeout exhaustion becomes LegacyTimeout, and received status failures preserve their specific category. Other transport failures become unavailable unless their cause is a timeout.

## Inspect both outcome and effect count

The runner commits a write, loses the response and replays the same supported operation. A correct implementation reports two calls, one server effect, success and no sentinel leakage. The starter may also achieve success, but its event function returns the entire unfiltered dictionary. Treat that leak as a failed requirement.

Run the unsupported-write and changed-payload tests. Assert server effects as well as caller result. Use the redaction tests to inject sentinel values through body, headers, query-like routes and error text. Do not erase useful correlation fields to make those checks pass.

The final SDK will store metrics separately from diagnostic events. Its request count includes all calls, retry count includes extra attempts and operation count includes each wrapper request operation. Each page request has its own final event. A received 200 can still produce a final bad-response outcome after schema validation.

## Verify and explain

```bash
uv run --locked --group integrations pytest -q courses/resilient-api-integrations/sessions/05-writes-diagnostics/lab/tests --variant starter
uv run --locked --group integrations python courses/resilient-api-integrations/sessions/05-writes-diagnostics/lab/run.py --variant starter
```

The untouched starter deliberately fails behavior checks. Keep test expectations fixed. After repair, predict and test a changed input, then explain the result aloud. Use [hints](hints.md) after an initial attempt and [reference notes](solution/README.md) last. The answer key is separate from [session prompts](../interview/questions.md).

After Python edits, restart the notebook kernel and run all cells. Confirm the selected path before interpreting output. Supplied checkpoints are cached by resolved file to preserve exception identity. A missing candidate file raises an error and never falls back to a solution.

Tests use fictional data and ephemeral loopback services where stated. They close services after execution. The runner's temporary files are removed on exit. Stop an optional manual simulator with Ctrl+C. Keep study evidence under ignored `.crash-course-artifacts/learner/your-alias/`. Do not publish completed personal measurement files.

Completion requires a passing candidate suite, changed-input evidence, a diagnosed failure and an explanation of the stated limits. Notebook execution alone is insufficient.
