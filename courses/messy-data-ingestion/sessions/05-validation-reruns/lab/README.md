# I05: Reconciliation and safe publication

Read [theory](../theory/README.md) or [offline HTML](../theory/lesson.html). Objectives: I05-A/B. Allow a provisional 90-minute block: 25 minutes of theory, 45 implementation/debugging and 20 spoken practice. These are estimates, not measured learner completion times.

Follow [shared setup](../../../../crash-course-kit/README.md) from the repository root. The ingestion core uses standard-library Python and the shared root environment:

```bash
uv sync --locked
uv run --locked pytest -q courses/messy-data-ingestion/sessions/05-validation-reruns/lab/tests --variant starter -m smoke
```

The [learner notebook](walkthrough.ipynb) imports the same selected Python as the terminal tests. A smoke or notebook pass proves that an experiment runs, not that the independent task passes. Explicitly supplied earlier checkpoints are permitted. A missing candidate never falls back to a solution.

Inspect the current candidate before editing:

```bash
uv run --locked python courses/messy-data-ingestion/sessions/05-validation-reruns/lab/run.py --variant starter
```

## Account for each known input once

Implement `process`, `publish` and the required caller behaviour in `starter/exercise.py`. The checkpoint explicitly supplies reviewed I02/I03/I04 modules. Do not import this session's solution. `process(items, contract, previous=..., ingested_at=...)` receives located parser items and returns documents, duplicates, review_candidates, quarantine, file_errors, blank_lines, outcomes and summary.

New/updated/unchanged compare canonical revisions against the previous published snapshot. A known doc_id with a new revision is updated. An already known doc_id/revision_id pair is unchanged. New means the doc_id was absent from that prior snapshot. First-run distinct revisions of one business item can both be new. History remains retained, with no implicit latest-version choice.

Duplicate receipts are separate from canonical accepted revisions. Quarantine retains every issue, source file, logical record, physical line, pipeline version, processing time and available raw input/excerpt. Accepted and duplicate evidence retain lineage and timestamps. Raw files remain unchanged.

Enforce records_read = new + updated + unchanged + duplicate + quarantined. Accepted equals new + updated + unchanged and must not be added again. Blank lines and unknown file remainders remain separate. Reason counts may exceed quarantined counts because one record can have several issues.

## Publish one complete run

Write each run to a unique private stage under output/runs/ with an INCOMPLETE marker. Write/flush the JSONL files and summary, finish the complete state, move to its final run name and atomically replace a same-directory CURRENT pointer last. `read_previous` reads only that committed COMPLETE snapshot and rejects corrupt pointers instead of resetting state.

The pointer contains the JSON string of the run name. Consumers follow it rather than enumerating output directories. A failed write leaves the old pointer and an incomplete stage. A failed pointer replacement can leave a complete unpointed run. No automatic cleanup deletes old evidence. This is a single-writer process-interruption guarantee, not power-loss durability or distributed concurrency.

The failure hook `fail_after=2` must stop after two staged files. The reference observer verifies the previous pointer bytes and published nine revisions after that failure. The untouched starter writes a flat documents file and never commits a snapshot.

## Explain a rerun

The core first run has 22 known records: nine accepted revisions, one duplicate and twelve quarantines. It separately reports two blank lines and three file failures. A later identical run has nine unchanged revisions. A later ingestion time must not alter content identity. Modify one known body and verify one updated accepted revision rather than double-counting it.

## Verify, explain and retain evidence

```bash
uv run --locked pytest -q courses/messy-data-ingestion/sessions/05-validation-reruns/lab/tests --variant starter
uv run --locked crash-course notebook courses/messy-data-ingestion/sessions/05-validation-reruns/lab/walkthrough.ipynb
```

Untouched starters deliberately fail behaviour checks. Keep test expectations and original fixtures unchanged. After repair, predict a changed input, reproduce its result and explain one failure aloud. Use [hints](hints.md) after an attempt and [reference notes](solution/README.md) last. Keep the separate answer key closed while answering [session prompts](../interview/questions.md).

Restart the notebook kernel after Python edits and run all cells. Check the printed selected path. Supplied checkpoints are cached to preserve exception identity. Executed notebooks and study evidence go to ignored artifacts. Temporary observer files are removed on exit. No external service requires cleanup. Deliberately retained publication stages belong to your chosen output directory.

Record actual time and assistance with [the measurement instructions](../../../MEASUREMENTS.md). Completion requires passing the candidate suite, changed-input evidence and a stated limit. Agent checks do not certify personal interview readiness.
