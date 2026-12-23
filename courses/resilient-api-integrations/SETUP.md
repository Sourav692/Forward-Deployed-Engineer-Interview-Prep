# Run the Notebook Course

Use the repository root and its shared Python 3.12 environment. Install uv using the [shared environment instructions](../crash-course-kit/README.md#set-up-the-shared-environment), then run:

```bash
uv sync --locked --group integrations
uv run --locked --group integrations crash-course doctor
uv run --locked --group integrations crash-course setup-filter
```

Open [00_setup.ipynb](notebooks/00_setup.ipynb) in a notebook editor and select the root `.venv` interpreter as its kernel. The editor needs to support Jupyter notebooks. No packages are installed by notebook cells. Continue through the [course overview](README.md) in order. You do not need to complete the shared record-validation Python exercise to start this course.

The fictional service uses public fixture tokens. Core examples use HTTPX's deterministic in-process transport. They require no account, external network call, Docker runtime, or separate server terminal. They do not measure connection pooling or production latency.

## Verify Your Notebook

Inside a notebook, run its exercise cells and then the check cell. **INCOMPLETE** means the exercise still fails its declared behaviour, even if the notebook ran without an unhandled exception. Read the named failures and keep the checks unchanged.

For fresh-kernel verification of your edited first notebook:

```bash
uv run --locked --group integrations python courses/resilient-api-integrations/verify.py --notebook courses/resilient-api-integrations/notebooks/01_requests_and_failures.ipynb
```

Use the corresponding path for later lessons. `--notebook` also accepts an explicit personal copy under the ignored artefacts directory. Preserve its tagged definition cells and lesson metadata. There is no fallback when a candidate is missing or unfinished.

To execute the untouched learner notebooks as an environment and demonstration check:

```bash
uv run --locked --group integrations python courses/resilient-api-integrations/verify.py --variant starter --smoke
```

A smoke pass is labelled **not completion**. Omitting `--smoke` requires every selected exercise to pass. The untouched starters deliberately fail that completion gate. Fresh-kernel evidence is written under ignored `.crash-course-artifacts/integrations/`; source notebooks remain unchanged.

Reference review is an explicit selection:

```bash
uv run --locked --group integrations python courses/resilient-api-integrations/verify.py --variant solution
```

This runs the setup reference and all nine lesson reference notebooks, including the worked variations and explanation answers. It provides authored-code evidence, not an independent learner result. Review the reference after your own attempt. The [setup reference](solutions/00_setup.ipynb) also answers the prerequisite questions and missing-ticket variation.

## Verify the Extended Capstone

After completing notebooks 07 and 08, combine your selected client and checkpoint collector:

```bash
uv run --locked --group integrations python courses/resilient-api-integrations/verify.py --extended --notebook courses/resilient-api-integrations/notebooks/08_resumable_checkpoints.ipynb --capstone courses/resilient-api-integrations/notebooks/07_ticket_client_capstone.ipynb
```

Both candidates must pass their individual contracts. The additional check interrupts a collection, validates the saved page, resumes with a different page size, and confirms completed state requires no network fetch. A fresh kernel executes notebook 08. The extension explicitly loads notebook 07's tagged definitions; it does not run its demonstrations or choose a reference.

For explicit reference verification of the same extension:

```bash
uv run --locked --group integrations python courses/resilient-api-integrations/verify.py --variant solution --extended
```

## Optional Physical HTTP Probe

The core fake-clock examples make failures reproducible without sleeping. To observe an actual read timeout against an owned loopback server, run this in a notebook cell:

```python
from integrations_course import physical_timeout_probe
physical_timeout_probe()
```

Expect `{"observed": "ReadTimeout", "calls": 1}`. The helper closes the client and shuts down only the server it created. This probe establishes a socket-level timeout observation, not a total cancellation guarantee or a benchmark. The existing manual simulator and six-session Python tests remain available for compatibility; the new course does not require their terminal workflow.

## Keep Your Work

Edit the learner notebook cells and save normally. Rerun changed cells and their checks. Before final verification, restart the kernel and run all cells. If you change a supplied Python prerequisite, restart the kernel because Python caches imported modules.

The scoped Git clean filter strips outputs and execution counts on staging while preserving your working-copy outputs. Keep personal timings, state files, executed notebooks, and assistance notes in ignored `.crash-course-artifacts/learner/your-alias/`. Do not use another learner's checkpoint path. The single-writer checkpoint extension does not coordinate concurrent writers.
