# Run the ingestion course

Use the repository root Python 3.12 environment and [shared setup](../crash-course-kit/README.md). The ingestion application uses the standard library. No separate dependency group, Docker engine, external account or API key is required.

```bash
uv sync --locked
uv run --locked crash-course doctor
```

Complete the shared Python/file/JSON diagnostic if needed. Then start [I01](sessions/01-schema/README.md) and follow I01 through I06. The course uses the locked Python environment and one root kernel. Do not install packages from notebook cells or create session environments.

Each lab selects `--variant starter` for candidate work and `--variant solution` for explicit reference review. A missing candidate raises an error. Later labs reuse named earlier reference checkpoints without substituting their own missing implementation.

Execute a learner notebook in a fresh kernel:

```bash
uv run --locked crash-course notebook courses/messy-data-ingestion/sessions/01-schema/lab/walkthrough.ipynb
```

Executed copies are written under ignored `.crash-course-artifacts/notebooks/`. Restart the kernel after Python edits and confirm the selected path. Committed notebooks contain no outputs or installation cells.

Run all session reference checks when reviewing the authored materials:

```bash
uv run --locked pytest -q courses/messy-data-ingestion/sessions/*/lab/tests --variant solution --import-mode=importlib
```

The CLI is exercised in [I06](sessions/06-chunking-export/lab/README.md). Keep output outside the immutable input directory. It returns 0 for clean completion, 3 for complete processing with quarantine/file evidence, 1 for failed execution/publication and 2 for invalid usage. The dirty fixture intentionally returns 3. The independent evaluator returns 0 when all acceptance tests pass.

No service needs cleanup. Temporary observer/experiment files are removed on exit. Your chosen published runs and incomplete stages remain available for diagnosis. Keep personal study and timing records local using [the measurement instructions](MEASUREMENTS.md).
