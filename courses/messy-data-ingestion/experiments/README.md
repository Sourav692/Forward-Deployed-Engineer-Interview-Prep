# Optional incremental and memory experiments

These follow the independent capstone and sit outside the provisional core timebox.

## Emit revision-index intent

`incremental.py` compares canonical revisions within one explicitly declared tenant/ACL/source scope. It emits new or metadata-changed revisions as upsert intent. Operational ingestion time is excluded from the comparison. It emits absent revisions as delete intent only when complete_snapshot=True.

A partial export's absence does not prove deletion. The core retains revision history, so this extension keys index intent by revision_id. It does not choose a latest revision, contact an index or execute deletions. A source with explicit deletion events would require an additional event contract. ACL/source scope changes need separately authorised manifests rather than mixing scopes.

Run its examples as behaviour checks:

```bash
uv run --locked pytest -q courses/messy-data-ingestion/experiments/tests
```

## Measure reader allocations separately from retained state

Predict the difference, then run:

```bash
uv run --locked python courses/messy-data-ingestion/experiments/memory.py --rows 10000
```

The script generates fictional JSONL in a temporary directory, compares consuming its reader incrementally with retaining all yielded rows, then removes the files. It reports peak Python traced allocations, not operating-system RSS, complete-pipeline memory or a speed benchmark. Actual values depend on the runtime and input size.

Repeat at a different row count and retain your measured output. A lazy reader does not bound a large row or the identity/review store. The current deduplication retains revisions and compares near-duplicate candidates pairwise. Propose a disk-backed identity store and candidate-index strategy, stating what they change and how you would verify scope/revision correctness. Those proposals are not implemented core guarantees.
