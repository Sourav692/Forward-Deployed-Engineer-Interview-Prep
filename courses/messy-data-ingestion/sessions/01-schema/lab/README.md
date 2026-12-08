# I01: Source profiling and contracts

Read [theory](../theory/README.md) or [offline HTML](../theory/lesson.html). Objectives: I01-A/B. Allow a provisional 90-minute block: 25 minutes of theory, 45 implementation/debugging and 20 spoken practice. These are estimates, not measured learner completion times.

Follow [shared setup](../../../../crash-course-kit/README.md) from the repository root. The ingestion core uses standard-library Python and the shared root environment:

```bash
uv sync --locked
uv run --locked pytest -q courses/messy-data-ingestion/sessions/01-schema/lab/tests --variant starter -m smoke
```

The [learner notebook](walkthrough.ipynb) imports the same selected Python as the terminal tests. A smoke or notebook pass proves that an experiment runs, not that the independent task passes. Explicitly supplied earlier checkpoints are permitted. A missing candidate never falls back to a solution.

Inspect the current candidate before editing:

```bash
uv run --locked python courses/messy-data-ingestion/sessions/01-schema/lab/run.py --variant starter
```

## Write the contract before changing data

Implement `data_dictionary`, `profile` and `review_contract` in `starter/exercise.py`. The dictionary must cover the source's twelve named fields plus the course's tenant/revision additions. The source count was previously recorded as thirteen in planning. The complete source actually lists twelve.

Inspect [the shared corpus](../../../corpus/README.md) and `corpus/contract.json`. Create a mapping note for helpdesk CSV and knowledge JSONL in your ignored study folder. Specify aliases, required fields, optional timestamps, unknown fields, allowed types, ACL encoding and missing-ID policy. Keep observations separate from source-owner decisions.

`profile(directory)` returns one report per flat input file, with extension, item-kind counts, observed field types and missing-value counts. It may use the explicitly supplied reviewed parser in support.py. It must not transform records, invent defaults or modify inputs. The independent parsing implementation comes in I02. Retain empty and unsupported files in the evidence.

`review_contract` returns open questions rather than guessing policies. Check content/access mappings, required fields, explicit scope defaults, ambiguous aliases, unknown-field and missing-ID choices, source names and runtime configuration. A clean review cannot establish that the owner intended the permissions. Document that human policy dependency.

## Change the contract deliberately

Start with the known contract. Then copy it into ignored artifacts and remove the tenant mapping. Change a permitted ACL default to an empty list and introduce one alias for two fields. Each should create a review question. Do not weaken checks to make the original contract appear accepted.

The reference profile shows eight files and a changed ACL type in kb-v2.jsonl. The untouched starter returns an empty profile/dictionary subset and no questions. Smoke proves only that its interface runs.

## Verify, explain and retain evidence

```bash
uv run --locked pytest -q courses/messy-data-ingestion/sessions/01-schema/lab/tests --variant starter
uv run --locked crash-course notebook courses/messy-data-ingestion/sessions/01-schema/lab/walkthrough.ipynb
```

Untouched starters deliberately fail behaviour checks. Keep test expectations and original fixtures unchanged. After repair, predict a changed input, reproduce its result and explain one failure aloud. Use [hints](hints.md) after an attempt and [reference notes](solution/README.md) last. Keep the separate answer key closed while answering [session prompts](../interview/questions.md).

Restart the notebook kernel after Python edits and run all cells. Check the printed selected path. Supplied checkpoints are cached to preserve exception identity. Executed notebooks and study evidence go to ignored artifacts. Temporary observer files are removed on exit. No external service requires cleanup. Deliberately retained publication stages belong to your chosen output directory.

Record actual time and assistance with [the measurement instructions](../../../MEASUREMENTS.md). Completion requires passing the candidate suite, changed-input evidence and a stated limit. Agent checks do not certify personal interview readiness.
