# I05: separate reference notes

Reading this makes the attempt assisted. Use it after your first implementation and keep a later unaided transfer attempt separate.

The reference classifies against a prior snapshot and publishes a complete multi-file run through one pointer. Failure injection keeps prior visibility. It retains every known input outcome and distinguishes failed unknown remainders from counted records.

From the repository root:

```bash
uv run --locked pytest -q courses/messy-data-ingestion/sessions/05-validation-reruns/lab/tests --variant solution
uv run --locked python courses/messy-data-ingestion/sessions/05-validation-reruns/lab/run.py --variant solution
uv run --locked crash-course notebook courses/messy-data-ingestion/sessions/05-validation-reruns/lab/solution/walkthrough.ipynb
```

The solution notebook imports this module, while the learner notebook selects starter. A successful reference run is not an independent learner pass.

The fictional contracts do not establish production source semantics, durable power-loss recovery, bounded deduplication memory or external index deletion behaviour.
