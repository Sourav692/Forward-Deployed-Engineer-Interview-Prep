# Reference solution

Review this after an independent attempt. `exercise.py` checks object shape, text type, and non-whitespace content in that order. It returns a reason at the first failed condition and never mutates the input.

Run the same behavior checks with the solution selected explicitly:

```bash
uv run --locked pytest -q courses/crash-course-kit/examples/record-validation/lab/tests --variant solution
uv run --locked crash-course notebook courses/crash-course-kit/examples/record-validation/lab/solution/walkthrough.ipynb
```

The five-record fixture yields two accepted and three quarantined outcomes. The function does not parse files, preserve provenance, infer public access, deduplicate, or publish output. Those behaviors belong to later course work and require their own contracts and tests.
