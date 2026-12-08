# I01: separate reference notes

Reading this makes the attempt assisted. Use it after your first implementation and keep a later unaided transfer attempt separate.

The reference profiles format observations with the supplied parser and reviews explicit policy declarations. The fourteen-field dictionary preserves all twelve source fields plus tenant and revision_id. A full test pass does not replace owner approval of real permissions.

From the repository root:

```bash
uv run --locked pytest -q courses/messy-data-ingestion/sessions/01-schema/lab/tests --variant solution
uv run --locked python courses/messy-data-ingestion/sessions/01-schema/lab/run.py --variant solution
uv run --locked crash-course notebook courses/messy-data-ingestion/sessions/01-schema/lab/solution/walkthrough.ipynb
```

The solution notebook imports this module, while the learner notebook selects starter. A successful reference run is not an independent learner pass.

The fictional contracts do not establish production source semantics, durable power-loss recovery, bounded deduplication memory or external index deletion behaviour.
