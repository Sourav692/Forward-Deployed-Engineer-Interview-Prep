# I06: separate reference notes

Reading this makes the attempt assisted. Use it after your first implementation and keep a later unaided transfer attempt separate.

The reference derives revision/policy-aware slices, preserves the complete metadata contract and publishes a verified multi-file snapshot. It distinguishes clean, partial-data and failed execution. Source-input fingerprints and changed-contract tests supplement the fixed fixture counts.

From the repository root:

```bash
uv run --locked pytest -q courses/messy-data-ingestion/sessions/06-chunking-export/lab/tests --variant solution
uv run --locked python courses/messy-data-ingestion/sessions/06-chunking-export/lab/run.py --variant solution courses/messy-data-ingestion/corpus/inbox .crash-course-artifacts/ingestion/reference
uv run --locked crash-course notebook courses/messy-data-ingestion/sessions/06-chunking-export/lab/solution/walkthrough.ipynb
```

The I06 dirty-corpus CLI intentionally exits 3 after publishing its complete diagnostics. Its behaviour suite and evaluator should exit 0 for the reference. The solution notebook imports this module, while the learner notebook selects starter. A successful reference run is not an independent learner pass.

The fictional contracts do not establish production source semantics, durable power-loss recovery, bounded deduplication memory or external index deletion behaviour.
