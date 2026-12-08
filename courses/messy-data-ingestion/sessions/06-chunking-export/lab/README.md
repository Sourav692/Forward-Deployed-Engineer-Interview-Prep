# I06: Reproducible chunks and independent CLI

Read [theory](../theory/README.md) or [offline HTML](../theory/lesson.html). Objectives: I06-A/B. Allow a provisional 90-minute block: 25 minutes of theory, 45 implementation/debugging and 20 spoken practice. These are estimates, not measured learner completion times.

Follow [shared setup](../../../../crash-course-kit/README.md) from the repository root. The ingestion core uses standard-library Python and the shared root environment:

```bash
uv sync --locked
uv run --locked pytest -q courses/messy-data-ingestion/sessions/06-chunking-export/lab/tests --variant starter -m smoke
```

The [learner notebook](walkthrough.ipynb) imports the same selected Python as the terminal tests. A smoke or notebook pass proves that an experiment runs, not that the independent task passes. Explicitly supplied earlier checkpoints are permitted. A missing candidate never falls back to a solution.

## Implement the selected capstone candidate

Complete `chunk_document` and `run_pipeline` in `starter/exercise.py`. The checkpoint supplies reviewed parsing, normalisation, identity, reconciliation and publication. The candidate still owns the final derivation and orchestration. Do not import this session's solution or the review repair during an independent attempt.

Character policy defaults are size=180 and overlap=30. Validate integer size/overlap, prefer heading/paragraph boundaries, then whitespace and finally hard cuts. Preserve exact start/end slices and every canonical character. Enforce forward progress. These are character units, not model token counts.

Every chunk must preserve scoped document/revision IDs, source namespace/ID/URI and physical location, title, record type, timestamps, pipeline version, tenant and explicit nonempty ACL. Keep the parent content_hash and add a separate chunk_content_hash. Fingerprint revision, complete policy identity, index and slice text for chunk_id. Reject inconsistent document fingerprints or missing access metadata.

The CLI compares previous published state, writes an input byte-hash manifest, rejects a changed input set before publication and forbids output inside the source directory. An unreadable hash remains unverified rather than fabricated. Preserve failure visibility and the complete CURRENT publication contract.

## Run the CLI and interpret its exit status

From the repository root, choose an ignored output directory:

```bash
uv run --locked python courses/messy-data-ingestion/sessions/06-chunking-export/lab/run.py --variant starter courses/messy-data-ingestion/corpus/inbox .crash-course-artifacts/ingestion/candidate
```

The course command selects starter explicitly. Once repaired, the deliberately dirty core corpus completes with exit status 3: it publishes a complete diagnostic run containing quarantines/file failures. Exit 0 means a complete clean run, 1 means run/publication failure and 2 means invalid usage. An exit-3 result is not a passing data-quality claim. Inspect summary and CURRENT.

Under the default policy, the reference produces nine accepted revisions and fifteen chunks, one duplicate, twelve known quarantines and three separate failed files. Rerun into the same output and compare IDs while the operational timestamp changes. Use a new output for an independent experiment.

## Independent and changed requirements

Use [the different capstone fixture](../../../capstone/fixtures/inbox/) after guided work. It has seven known records, four accepted revisions, one duplicate, two quarantines and four default chunks. This is public acceptance data. A facilitator can supply a different unseen variant. No agent result establishes a human unseen-test pass.

Then change size/overlap and the body/ACL mapping contract. Retain a failing regression before adapting v2. Do not edit fixtures or weaken checks to hide the drift. Attempt [the unfamiliar exporter review](../../../interview/code-review/README.md) before opening its key.

Submit runnable Python, test/CLI evidence for both fixtures, a pipeline diagram, a short decision record and a two-minute explanation. Cover identity, access, source timestamps, count boundaries, publication, changed inputs and one production limit. The initial 90-minute block is provisional. Record overrun instead of dropping acceptance requirements. Optional extensions remain outside it.

## Verify, explain and retain evidence

```bash
uv run --locked pytest -q courses/messy-data-ingestion/sessions/06-chunking-export/lab/tests --variant starter
uv run --locked crash-course notebook courses/messy-data-ingestion/sessions/06-chunking-export/lab/walkthrough.ipynb
```

Untouched starters deliberately fail behaviour checks. Keep test expectations and original fixtures unchanged. After repair, predict a changed input, reproduce its result and explain one failure aloud. Use [hints](hints.md) after an attempt and [reference notes](solution/README.md) last. Keep the separate answer key closed while answering [session prompts](../interview/questions.md).

Restart the notebook kernel after Python edits and run all cells. Check the printed selected path. Supplied checkpoints are cached to preserve exception identity. Executed notebooks and study evidence go to ignored artifacts. Temporary observer files are removed on exit. No external service requires cleanup. Deliberately retained publication stages belong to your chosen output directory.

Record actual time and assistance with [the measurement instructions](../../../MEASUREMENTS.md). Completion requires passing the candidate suite, changed-input evidence and a stated limit. Agent checks do not certify personal interview readiness.
