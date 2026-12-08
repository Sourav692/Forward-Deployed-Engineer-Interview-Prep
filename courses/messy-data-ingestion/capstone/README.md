# Independent directory-to-JSONL capstone

Complete [I06's selected candidate](../sessions/06-chunking-export/lab/README.md) after I01 through I05. Earlier reviewed checkpoints are explicitly allowed. Keep I06's own solution, reference notebook and interview keys closed during an independent attempt.

Build a CLI that reads the flat mixed input directory, validates declared mappings, preserves source/access metadata, deduplicates revisions, derives bounded chunks and publishes documents, chunks, duplicate/quarantine/file evidence and a reconciled summary. Preserve raw files and one complete CURRENT snapshot. Deliberate data defects must remain visible in counts and exit status.

Use both the shared core corpus and [the different acceptance fixture](fixtures/inbox/). The latter is public test data rather than proof of a human unseen assessment. A facilitator can vary identifiers, paragraph boundaries, missing fields or drift after the first attempt. The changed contract requires explicit mapping/encoding adaptation, not guessed coercion.

Run the evaluator from the repository root:

```bash
uv run --locked python courses/messy-data-ingestion/capstone/verify.py --variant starter
```

The untouched starter fails. The evaluator runs I06's complete suite, including accounting, metadata, identity, change, publication and both fixture variants. A passing evaluator exits 0. The dirty-corpus CLI itself exits 3 on completed partial data, as documented in the lab.

Submit runnable Python, original/changed regression evidence, a pipeline diagram, a short decision record and a two-minute explanation of one rejected record, revision/scope policy, chunk derivation, partial output recovery and production limits. Record actual time and help. Attempt [the unfamiliar-code review](../interview/code-review/README.md) before its separate key.

No external service requires cleanup. Temporary checks remove their scratch directories. Your explicitly chosen snapshots/incomplete stages remain for diagnosis. The core does not certify transactional input isolation, power-loss durability, competing writers, bounded deduplication memory or external index deletion. Continue with the [cumulative mock](../interview/mock-interview.md) and [provisional rubric](../interview/rubric.md).

After all three capstones, the optional [combined project](../../combined-project/README.md) runs this course's work with the other two under one Compose project.
