# R06: Independent resilient ticket client

Read [theory](../theory/README.md) or [offline HTML](../theory/lesson.html). This lab covers R06-A and R06-B. Allow 90 minutes provisionally: 20 for theory, 50 for implementation/debugging and 20 for spoken practice. Personal timing remains unmeasured. See [measurement instructions](../../../MEASUREMENTS.md).

Run from the repository root after the [shared setup](../../../../crash-course-kit/README.md). Use the root Python 3.12 environment:

```bash
uv sync --locked --group integrations
uv run --locked --group integrations pytest -q courses/resilient-api-integrations/sessions/06-capstone/lab/tests --variant starter -m smoke
uv run --locked --group integrations python courses/resilient-api-integrations/sessions/06-capstone/lab/run.py --variant starter
```

Smoke only checks that the scaffold can run. It does not establish that the task is complete. The [learner notebook](walkthrough.ipynb) imports the same selected Python module, displays fictional fixtures and inspects intermediate evidence. No installs or application-code copies belong in notebook cells.

## Candidate-owned orchestration

Complete `IntegrationClient.request_json` and `decode_ticket` in `starter/exercise.py`. `checkpoint.py` explicitly supplies the earlier reviewed client, retry, hint/pagination and write/diagnostic policies. You may reuse those. Do not import this session's solution or the code-review repair. The selected module must own the final orchestration. Tests load exactly the selected variant.

Keep the caller API: get_ticket, create_ticket and list_tickets. Required behavior includes selected transient recovery, permanent auth/status failure, safe supported writes, rejection of unsupported replay, one shared budget, response validation, scoped resume and bounded diagnostics with separate metrics. Use schema_version=1 by default. A version-two fixture renames id to ticket_id. Normalize it to the same canonical caller ticket and reject conflicting identifiers. Apply the adapter to page items too.

The retry owner schedules calls and waits. The raw sender does neither. `request_json` validates required fields after a successful response and rejects a late decoded result. A collection passes its remaining outer deadline to every page request. Do not reset the whole budget for every page.

## Independent submission

Work from the candidate and public behavior tests. Reserve an initial 90-minute block: 20 for design/theory, 50 for implementation/debugging and 20 for explanation. These are provisional allocations, not observed completion times. Record overrun separately rather than dropping acceptance requirements.

Retain your Python implementation, terminal results for the original and changed cases, a request/ownership diagram, a short decision record and a two-minute spoken explanation. Explain retry ownership, write uncertainty, schema compatibility, resume guarantees and one production limit. If you use the walkthrough, hints, reference or answer key, record that assistance. A later unaided transfer attempt is separate evidence.

The fixtures are visible acceptance examples. A facilitator can choose a different order of the supported failures or a smaller budget without showing a worked answer. An agent run cannot certify that a human passed an unseen assessment.

## Changed requirements and unfamiliar code

After the baseline passes, run the version-two and changed-page-size tests. Show the original failure, your adapter or boundary change and a regression result. Preserve the canonical response type.

Then attempt [the unfamiliar-code review](../../../interview/code-review/README.md). Reproduce its combined call count and elapsed-budget defect before repairing it. Keep its separate key closed. The probe's --check mode fails on the planted implementation and passes on a correct one-owner repair.

## End-to-end evidence

The suite includes actual loopback HTTP recovery and physical read-timeout/lost-response cases. It closes each server/client afterward. `run.py` and notebooks instead use deterministic transport and clocks to make call, wait, event and counter state inspectable. They do not replace the acceptance suite or prove production throughput.

The reference experiment performs a three-call read recovery, a two-call supported write recovery and three page requests. Expect eight calls, one effect, three extra attempts, five request operations and five final events. Inspect attempt events separately. Fake-clock waits total 0.5 seconds. No external service or credentials are required.

Optional asynchronous concurrency and circuit-breaker work follows this capstone. Define interaction with the same budget/retry owner before implementing an extension. Use the [cumulative mock](../../../interview/mock-interview.md) and [rubric](../../../interview/rubric.md) for a separate observed interview assessment. Their thresholds remain provisional.

## Verify and explain

```bash
uv run --locked --group integrations pytest -q courses/resilient-api-integrations/sessions/06-capstone/lab/tests --variant starter
uv run --locked --group integrations python courses/resilient-api-integrations/sessions/06-capstone/lab/run.py --variant starter
```

The untouched starter deliberately fails behavior checks. Keep test expectations fixed. After repair, predict and test a changed input, then explain the result aloud. Use [hints](hints.md) after an initial attempt and [reference notes](solution/README.md) last. The answer key is separate from [session prompts](../interview/questions.md).

After Python edits, restart the notebook kernel and run all cells. Confirm the selected path before interpreting output. Supplied checkpoints are cached by resolved file to preserve exception identity. A missing candidate file raises an error and never falls back to a solution.

Tests use fictional data and ephemeral loopback services where stated. They close services after execution. The runner's temporary files are removed on exit. Stop an optional manual simulator with Ctrl+C. Keep study evidence under ignored `.crash-course-artifacts/learner/your-alias/`. Do not publish completed personal measurement files.

Completion requires a passing candidate suite, changed-input evidence, a diagnosed failure and an explanation of the stated limits. Notebook execution alone is insufficient.
