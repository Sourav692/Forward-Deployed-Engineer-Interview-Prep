# Record validation lab

This small example verifies the shared course workflow. It does not replace an ingestion course session. Read [theory](../theory/README.md) or its [offline HTML](../theory/lesson.html) before the lab.

Run commands from the repository root after the [shared setup](../../../README.md). The fixture contains fictional data and requires no API key or service.

## Guided inspection

Open `walkthrough.ipynb` with the root `.venv` interpreter. It imports the starter explicitly, inspects the fixture, and reports unclassified outcomes. Every starter cell should run. That verifies setup, not completion of the validation task.

The terminal path exercises the same module. Start with the smoke check:

```bash
uv run --locked pytest -q courses/crash-course-kit/examples/record-validation/lab/tests --variant starter -m smoke
```

## Independent implementation

Complete `classify(record)` in `starter/exercise.py`. Return an outcome and reason. Accept an object only when its `text` value is a string containing a non-whitespace character. Accepted records return `("accepted", None)`. Invalid records return `("quarantined", reason)` with a nonempty reason. Leave the input unchanged. Keep this interface stable so both notebook and terminal tests select the same implementation.

Run the behavior checks:

```bash
uv run --locked pytest -q courses/crash-course-kit/examples/record-validation/lab/tests --variant starter
```

The untouched starter deliberately fails seven behavior checks. Those failures describe the work to complete. They are not skipped or marked as expected failures, and no solution import repairs them automatically. After implementation, all eight tests should pass.

Use [hints](hints.md) only after an independent attempt. The [solution](solution/README.md) and its notebook are separate review material.

## Completion evidence

- [ ] The smoke check passes with the starter selected.
- [ ] All behavior checks pass after editing the starter.
- [ ] The fixture reconciles to two accepted and three quarantined records.
- [ ] Arrays, null, blank text, missing text, and numeric text receive reasons.
- [ ] The input objects remain unchanged.
- [ ] Explain why this contract does not establish access rights or deduplication.

No external resources are created. Executed notebook copies live under `.crash-course-artifacts/`. Source fixtures and authored notebooks stay unchanged during the command-line execution check.
