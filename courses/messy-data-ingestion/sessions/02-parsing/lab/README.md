# I02: Located readers and error boundaries

Read [theory](../theory/README.md) or [offline HTML](../theory/lesson.html). Objectives: I02-A/B. Allow a provisional 90-minute block: 25 minutes of theory, 45 implementation/debugging and 20 spoken practice. These are estimates, not measured learner completion times.

Follow [shared setup](../../../../crash-course-kit/README.md) from the repository root. The ingestion core uses standard-library Python and the shared root environment:

```bash
uv sync --locked
uv run --locked pytest -q courses/messy-data-ingestion/sessions/02-parsing/lab/tests --variant starter -m smoke
```

The [learner notebook](walkthrough.ipynb) imports the same selected Python as the terminal tests. A smoke or notebook pass proves that an experiment runs, not that the independent task passes. Explicitly supplied earlier checkpoints are permitted. A missing candidate never falls back to a solution.

Inspect the current candidate before editing:

```bash
uv run --locked python courses/messy-data-ingestion/sessions/02-parsing/lab/run.py --variant starter
```

## Implement the reader item contract

Complete the JSONL/CSV/directory readers in `starter/exercise.py`. Supplied helpers and the text reader can be reused. Every yielded dictionary has kind and source_file. Kinds are file (inventory event), record, error, blank and file_error. Located known records/errors include record_number and starting line. Blank items name a physical line but consume no logical record number.

For JSONL, decode each nonblank byte line independently. Malformed JSON, wrong object shape and invalid UTF-8 become located error items with reason/detail and a raw excerpt bounded to 200 characters. Continue later lines. Do not hide an error inside a nominally valid record dictionary.

For CSV, validate UTF-8, use newline='' and strict quoting, preserve the header mapping and track reader.line_num to find the next row's starting physical line. Reject duplicate/empty headers as file failures. Short rows remain record errors. A damaged quote stops the file with records_before rather than guessing the remainder's record count. Byte-offset tests cover invalid sequences split across decoder blocks.

`read_directory` processes one flat directory in filename order, reports inventory even for empty files, and reports unsupported files or I/O failures. Keep previously yielded records when a later read fails. `write_quarantine` writes record/file errors separately with reasons and locations. `summarize` counts files, known records, errors, blank lines and failed remainders without conflating them.

## Reproduce the different failure boundaries

The first CSV logical record spans physical lines 2 through 4, and the next starts at line 5. A blank physical line is line 9. A short row starts at line 10. The damaged CSV emits two known records before its failed remainder. The JSONL fixture permits recovery after its bad byte line.

The reference summary has eight files, eighteen parsed records, four record errors, two blanks and three file failures. Known records read is 22. The untouched starter may stop on UnicodeDecodeError and skips unsupported/blank evidence. The observer captures that exception class without pretending the task passed.

Add an empty file and a delayed I/O failure in scratch fixtures. Explain why a generator can still buffer one large row/document and why the downstream identity store is a separate memory question.

## Verify, explain and retain evidence

```bash
uv run --locked pytest -q courses/messy-data-ingestion/sessions/02-parsing/lab/tests --variant starter
uv run --locked crash-course notebook courses/messy-data-ingestion/sessions/02-parsing/lab/walkthrough.ipynb
```

Untouched starters deliberately fail behaviour checks. Keep test expectations and original fixtures unchanged. After repair, predict a changed input, reproduce its result and explain one failure aloud. Use [hints](hints.md) after an attempt and [reference notes](solution/README.md) last. Keep the separate answer key closed while answering [session prompts](../interview/questions.md).

Restart the notebook kernel after Python edits and run all cells. Check the printed selected path. Supplied checkpoints are cached to preserve exception identity. Executed notebooks and study evidence go to ignored artifacts. Temporary observer files are removed on exit. No external service requires cleanup. Deliberately retained publication stages belong to your chosen output directory.

Record actual time and assistance with [the measurement instructions](../../../MEASUREMENTS.md). Completion requires passing the candidate suite, changed-input evidence and a stated limit. Agent checks do not certify personal interview readiness.
