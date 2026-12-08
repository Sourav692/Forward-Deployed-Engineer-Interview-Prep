# R06: reference explanation

Open this after attempting the task. Reading it makes that attempt assisted.

The reference composes the earlier policies without another loop, maintains counters per actual call/request operation, emits final diagnostics after validation and uses the same decoder for pages. Supported lost-response writes create one effect. The v2 adapter normalizes ticket_id while rejecting disagreement with id.

Run from the repository root:

```bash
uv run --locked --group integrations pytest -q courses/resilient-api-integrations/sessions/06-capstone/lab/tests --variant solution
uv run --locked --group integrations python courses/resilient-api-integrations/sessions/06-capstone/lab/run.py --variant solution
uv run --locked --group integrations crash-course notebook courses/resilient-api-integrations/sessions/06-capstone/lab/solution/walkthrough.ipynb
```

The reference notebook imports this module. The learner notebook imports starter/exercise.py. Complete your candidate and run --variant starter again to verify the selected path, then attempt a changed input without referring to this explanation.

The local simulator and fake clock demonstrate the declared course contract. They do not establish production durability, fleet coordination or a human readiness score.
