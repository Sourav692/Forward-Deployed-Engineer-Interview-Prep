# R04: reference explanation

Open this after attempting the task. Reading it makes that attempt assisted.

The reference feeds delays into R03, preserving one retry owner. It atomically publishes a scoped versioned JSON state, validates snapshots and cycles, merges exact duplicates, and stops on conflicting data. A failed replacement leaves the old file unchanged. Completed state avoids another fetch.

Run from the repository root:

```bash
uv run --locked --group integrations pytest -q courses/resilient-api-integrations/sessions/04-rate-limits-pagination/lab/tests --variant solution
uv run --locked --group integrations python courses/resilient-api-integrations/sessions/04-rate-limits-pagination/lab/run.py --variant solution
uv run --locked --group integrations crash-course notebook courses/resilient-api-integrations/sessions/04-rate-limits-pagination/lab/solution/walkthrough.ipynb
```

The reference notebook imports this module. The learner notebook imports starter/exercise.py. Complete your candidate and run --variant starter again to verify the selected path, then attempt a changed input without referring to this explanation.

The local simulator and fake clock demonstrate the declared course contract. They do not establish production durability, fleet coordination or a human readiness score.
