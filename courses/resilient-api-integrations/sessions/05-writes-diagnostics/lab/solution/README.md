# R05: reference explanation

Open this after attempting the task. Reading it makes that attempt assisted.

The reference requires declared support and a key, emits bounded allowlisted events, and maps policy failures to stable caller errors. Its supported lost-response experiment produces one effect across two calls. The no-support case makes only one call and reports uncertainty.

Run from the repository root:

```bash
uv run --locked --group integrations pytest -q courses/resilient-api-integrations/sessions/05-writes-diagnostics/lab/tests --variant solution
uv run --locked --group integrations python courses/resilient-api-integrations/sessions/05-writes-diagnostics/lab/run.py --variant solution
uv run --locked --group integrations crash-course notebook courses/resilient-api-integrations/sessions/05-writes-diagnostics/lab/solution/walkthrough.ipynb
```

The reference notebook imports this module. The learner notebook imports starter/exercise.py. Complete your candidate and run --variant starter again to verify the selected path, then attempt a changed input without referring to this explanation.

The local simulator and fake clock demonstrate the declared course contract. They do not establish production durability, fleet coordination or a human readiness score.
