# I02: separate reference notes

Reading this makes the attempt assisted. Use it after your first implementation and keep a later unaided transfer attempt separate.

The reference preserves all trustworthy boundaries and emits separate record/file/blank evidence. Its UTF-8 preflight uses fixed decoder blocks. Text documents and individual rows can still be large. Other files continue after a reported file failure.

From the repository root:

```bash
uv run --locked pytest -q courses/messy-data-ingestion/sessions/02-parsing/lab/tests --variant solution
uv run --locked python courses/messy-data-ingestion/sessions/02-parsing/lab/run.py --variant solution
uv run --locked crash-course notebook courses/messy-data-ingestion/sessions/02-parsing/lab/solution/walkthrough.ipynb
```

The solution notebook imports this module, while the learner notebook selects starter. A successful reference run is not an independent learner pass.

The fictional contracts do not establish production source semantics, durable power-loss recovery, bounded deduplication memory or external index deletion behaviour.
