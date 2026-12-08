# R01: Contracts and failure semantics

Read [theory](../theory/README.md) or [offline HTML](../theory/lesson.html). This lab covers R01-A and R01-B. Allow 90 minutes provisionally: 25 for theory, 45 for implementation/debugging and 20 for spoken practice. Personal timing remains unmeasured. See [measurement instructions](../../../MEASUREMENTS.md).

Run from the repository root after the [shared setup](../../../../crash-course-kit/README.md). Use the root Python 3.12 environment:

```bash
uv sync --locked --group integrations
uv run --locked --group integrations pytest -q courses/resilient-api-integrations/sessions/01-contracts/lab/tests --variant starter -m smoke
uv run --locked --group integrations python courses/resilient-api-integrations/sessions/01-contracts/lab/run.py --variant starter
```

Smoke only checks that the scaffold can run. It does not establish that the task is complete. The [learner notebook](walkthrough.ipynb) imports the same selected Python module, displays fictional fixtures and inspects intermediate evidence. No installs or application-code copies belong in notebook cells.

## Define actions before adding retries

Implement `classify` in `starter/exercise.py`. It returns a dictionary containing `retry`, `action` and `error`. It must not call the service, sleep or change state. Classify a status or a named transport/data signal under the same selected policy used later in R03.

Inspect `fixtures/scenario.json`. An unsupported POST receiving 503 must return `retry=False`, `action=reconcile` and `error=UnsafeWrite`. A successful 2xx returns the result. Read methods are GET, HEAD and OPTIONS, normalized for case and whitespace. Other methods need `replay_safe=True` before another attempt is eligible. This boolean represents an established service contract, not a header guess.

Use bounded_retry for eligible connect/read timeout or selected 408/502/503/504 reads. A replay-safe 429 uses honor_hint_or_backoff. Invalid JSON/schema uses reject_response. Other connection errors use investigate_transport. Auth actions distinguish an explicit expired reason from invalid credentials. Check the tests for the complete interface and invalid-input contract.

Before coding, write a one-page contract in your ignored study folder. Specify one read and one create endpoint, method/path, auth/permissions, inputs, success fields, typed failures, side effects, retry eligibility and excluded diagnostic fields. Use the decision table to justify each caller action.

## Observe a committed effect without a response

The runner uses the shared simulator with idempotency disabled, commits one fictional creation request, then raises ReadTimeout. Inspect `server_effects=1` alongside the selected classifier decision. The client does not get that state counter in a real integration. Write a possible reconciliation design, identifying which service interface it would require.

The starter returns a success classification for every observation. It can run but fails the failure contracts. After repair, the runner shows an unsafe decision for the lost-response write. Change the method to GET in a scratch experiment, then change the status to 403. Explain why those changes require different actions.

Keep transport, status and payload evidence distinct. A generic connection error is excluded by this course's retry selection. A timeout does not prove zero effects. Add a case where a successful first POST returns normally even though replay is unsafe.

## Verify and explain

```bash
uv run --locked --group integrations pytest -q courses/resilient-api-integrations/sessions/01-contracts/lab/tests --variant starter
uv run --locked --group integrations python courses/resilient-api-integrations/sessions/01-contracts/lab/run.py --variant starter
```

The untouched starter deliberately fails behavior checks. Keep test expectations fixed. After repair, predict and test a changed input, then explain the result aloud. Use [hints](hints.md) after an initial attempt and [reference notes](solution/README.md) last. The answer key is separate from [session prompts](../interview/questions.md).

After Python edits, restart the notebook kernel and run all cells. Confirm the selected path before interpreting output. Supplied checkpoints are cached by resolved file to preserve exception identity. A missing candidate file raises an error and never falls back to a solution.

Tests use fictional data and ephemeral loopback services where stated. They close services after execution. The runner's temporary files are removed on exit. Stop an optional manual simulator with Ctrl+C. Keep study evidence under ignored `.crash-course-artifacts/learner/your-alias/`. Do not publish completed personal measurement files.

Completion requires a passing candidate suite, changed-input evidence, a diagnosed failure and an explanation of the stated limits. Notebook execution alone is insufficient.
