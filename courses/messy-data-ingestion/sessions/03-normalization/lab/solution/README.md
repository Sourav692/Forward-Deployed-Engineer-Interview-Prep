# I03: separate reference notes

Reading this makes the attempt assisted. Use it after your first implementation and keep a later unaided transfer attempt separate.

The reference repairs F-05, normalises NFC/newlines without blanket body stripping, retains original times and rejects uncertain dates/zones. Unknown fields, alias conflicts and changed types become named issues. The source contract defines the minimum content threshold.

From the repository root:

```bash
uv run --locked pytest -q courses/messy-data-ingestion/sessions/03-normalization/lab/tests --variant solution
uv run --locked python courses/messy-data-ingestion/sessions/03-normalization/lab/run.py --variant solution
uv run --locked crash-course notebook courses/messy-data-ingestion/sessions/03-normalization/lab/solution/walkthrough.ipynb
```

The solution notebook imports this module, while the learner notebook selects starter. A successful reference run is not an independent learner pass.

The fictional contracts do not establish production source semantics, durable power-loss recovery, bounded deduplication memory or external index deletion behaviour.
