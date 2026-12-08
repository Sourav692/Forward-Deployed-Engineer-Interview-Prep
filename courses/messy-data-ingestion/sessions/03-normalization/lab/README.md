# I03: Normalisation, timestamps and schema drift

Read [theory](../theory/README.md) or [offline HTML](../theory/lesson.html). Objectives: I03-A/B. Allow a provisional 90-minute block: 25 minutes of theory, 45 implementation/debugging and 20 spoken practice. These are estimates, not measured learner completion times.

Follow [shared setup](../../../../crash-course-kit/README.md) from the repository root. The ingestion core uses standard-library Python and the shared root environment:

```bash
uv sync --locked
uv run --locked pytest -q courses/messy-data-ingestion/sessions/03-normalization/lab/tests --variant starter -m smoke
```

The [learner notebook](walkthrough.ipynb) imports the same selected Python as the terminal tests. A smoke or notebook pass proves that an experiment runs, not that the independent task passes. Explicitly supplied earlier checkpoints are permitted. A missing candidate never falls back to a solution.

Inspect the current candidate before editing:

```bash
uv run --locked python courses/messy-data-ingestion/sessions/03-normalization/lab/run.py --variant starter
```

## Repair the source normaliser

Complete `normalize_text`, `parse_timestamp` and the contract-sensitive parts of `canonicalize`. The starter deliberately adapts the source's literal backslash-n defect and indentation stripping. Test actual characters, not only printed appearance.

Use NFC, real newline conversion, trailing-space/tab removal, at most one blank line and surrounding-newline removal. Preserve leading indentation, body case and punctuation. This fixture policy treats Markdown trailing spaces as incidental. A source using them as meaningful hard breaks would need another policy.

Timestamp inputs with explicit offsets convert to whole-second UTC. Missing optional values remain None. Naive values need the declared source zone. Slash dates need an explicit format. Reject ambiguous/nonexistent local times rather than choosing one fold. Keep source_timestamps alongside normalised fields. Ingestion time belongs to later operational metadata.

`canonicalize(item, source_contract)` returns record=None with an issues list when any issue exists. Known aliases with different supplied values conflict. Unknown fields quarantine unless explicitly ignored. Required strings, allowed record types, ACL encoding and minimum twenty non-whitespace characters must follow the contract. The v1 knowledge contract accepts ACL lists, not automatic string coercion.

## Demonstrate changed-source behaviour

A renamed body_text field under v1 produces unknown_field and missing_required text. A string replacing the knowledge ACL list produces type_changed. Keep the raw input unchanged, copy the contract and approve a v2 alias/encoding separately. The capstone test demonstrates acceptance only after that explicit change.

The reference accepts ten canonical records before deduplication and reports eight schema/data rejections from the eighteen parsed objects. The other four known parser errors belong to I02. An invalid source time can produce multiple issues, but that input still has only one terminal quarantine outcome later.

Compare the indented runbook, actual CRLF conversion, decomposed accent, optional extra field, conflicting alias and naive/ambiguous dates. Explain why changing a normalisation policy can change content fingerprints.

## Verify, explain and retain evidence

```bash
uv run --locked pytest -q courses/messy-data-ingestion/sessions/03-normalization/lab/tests --variant starter
uv run --locked crash-course notebook courses/messy-data-ingestion/sessions/03-normalization/lab/walkthrough.ipynb
```

Untouched starters deliberately fail behaviour checks. Keep test expectations and original fixtures unchanged. After repair, predict a changed input, reproduce its result and explain one failure aloud. Use [hints](hints.md) after an attempt and [reference notes](solution/README.md) last. Keep the separate answer key closed while answering [session prompts](../interview/questions.md).

Restart the notebook kernel after Python edits and run all cells. Check the printed selected path. Supplied checkpoints are cached to preserve exception identity. Executed notebooks and study evidence go to ignored artifacts. Temporary observer files are removed on exit. No external service requires cleanup. Deliberately retained publication stages belong to your chosen output directory.

Record actual time and assistance with [the measurement instructions](../../../MEASUREMENTS.md). Completion requires passing the candidate suite, changed-input evidence and a stated limit. Agent checks do not certify personal interview readiness.
