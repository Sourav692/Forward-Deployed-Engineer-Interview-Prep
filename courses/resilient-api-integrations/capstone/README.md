# Independent ticket-client capstone

The default course capstone is now [notebook 07](../notebooks/07_ticket_client_capstone.ipynb). Complete it inside the notebook. Add [notebook 08](../notebooks/08_resumable_checkpoints.ipynb) for the extended persistent-resume milestone. The Python instructions below remain for existing links and importable compatibility consumers.

Complete [R06's candidate task](../sessions/06-capstone/lab/README.md) after R01 through R05. It covers R06-A/B and integrates the earlier contracts. The candidate entry is `sessions/06-capstone/lab/starter/exercise.py`. Its explicit earlier-session checkpoints are allowed. The same session's solution, notebook solution and interview keys remain closed during an independent attempt.

Implement read, create and resumed collection against the fictional service. Preserve one retry owner, selected failures, one caller budget, safe supported writes, auth/schema errors, canonical ticket results and allowlisted diagnostics. Observe calls, effects, waits, persisted state and caller failures under injected faults. The changed requirement uses version-two identifier fields and a different page size. The unfamiliar-code review requires a failing reproduction and a repair.

From the repository root:

```bash
uv run --locked --group integrations python courses/resilient-api-integrations/capstone/verify.py --variant starter
```

The evaluator runs the complete R06 behavior suite on the selected candidate. An untouched starter fails it. Its tests include deterministic failures and ephemeral real HTTP timeouts, not external accounts. Preserve the checks and fixtures. A facilitator can vary supported sequences or budgets without revealing a worked answer.

Submit runnable Python, regression results for baseline and changed cases, an ownership diagram, a short decision record and a two-minute explanation of effects, time, compatibility and remaining limits. Record assistance and actual time. Passing these checks is implementation evidence. The [cumulative mock](../interview/mock-interview.md) and [provisional rubric](../interview/rubric.md) assess interview performance separately.

Tests close their servers. Optional manual simulator processes stop with Ctrl+C. Resume files contain the snapshot and records they describe. Keep personal work under ignored artifacts and choose a new checkpoint path deliberately for a new collection. The core does not promise strict in-flight cancellation, durable server keys, multiple checkpoint writers or fleet-wide quota coordination.

The separate [reference notes](../sessions/06-capstone/lab/solution/README.md) and `--variant solution` evaluator are for review after an attempt.

After all three capstones, the optional [combined project](../../combined-project/README.md) runs this course's work with the other two under one Compose project.
