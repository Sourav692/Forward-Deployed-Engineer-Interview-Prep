# Engineering crash course setup

This kit supplies the file structure, execution tools, and authoring examples for Docker for AI Engineers, Resilient API Integrations, and Messy Data Ingestion. All three courses are authored. The [release guide](RELEASE.md) describes the offline archive and how to check it. The included record-validation example checks the workflow and does not count as a completed course session.

The [integrations course](../resilient-api-integrations/README.md) now uses four phases and seven core notebooks. Follow its [setup](../resilient-api-integrations/SETUP.md) and edit its exercise cells directly. The module-first examples below still apply to the other courses and retained compatibility labs. The integrations course does not require the record-validation Python exercise.

## Set up the shared environment

Install [uv](https://docs.astral.sh/uv/getting-started/installation/), clone the repository, and run these commands from the repository root:

```bash
uv sync --locked
uv run --locked crash-course doctor
uv run --locked crash-course setup-filter
uv run --locked pytest -q
```

All three crash courses share the root `pyproject.toml`, `uv.lock`, and `.venv`. The supported interpreter is Python 3.12. The lockfile fixes dependency versions, and [locked synchronization](https://docs.astral.sh/uv/concepts/projects/sync/) refuses an outdated lockfile. Development dependencies include notebook execution and validation tools. The existing RAG course retains its separate environment. No packages are installed from notebook cells.

`doctor` checks the active interpreter, shared helpers, dependency imports, JSON decoding, and exception handling. Before starting the integrations course, explain how a request differs from a response and what 200, 401, 403, 429, and 503 mean. Before ingestion, read a JSON object from a file and handle a malformed input. Learners who cannot complete those tasks need the course's prerequisite bridge before timed sessions. This diagnostic does not certify interview readiness.

For the manual bridge, set the non-secret `CRASH_COURSE_DIAGNOSTIC` environment variable to `ready` in your terminal and rerun `doctor`. Its final lines should show that value. Then predict which records in the validation fixture are accepted and complete the independent Python task. Explain a permanent authentication failure and a temporary rate-limit response in your own words. If any part is unfamiliar, practice Python file handling, exceptions, dictionaries, and HTTP response classes before starting the timed course. No credentials belong in this diagnostic variable.

Docker sessions additionally require a working local Docker runtime and Compose. They will provide their own service startup and cleanup checks. The setup example needs neither Docker nor an external service or API key. Setup has been exercised on the author's macOS clone. Linux and Windows execution must be verified during the course pilot before broader platform support is claimed.

## Run a lab with explicit code selection

The [validation lab](examples/record-validation/lab/README.md) has one contract and two implementations. `starter/exercise.py` is selected by default. `solution/exercise.py` is loaded only when explicitly requested. A missing starter raises an error instead of using a reference solution.

```bash
uv run --locked pytest -q courses/crash-course-kit/examples/record-validation/lab/tests --variant starter -m smoke
uv run --locked pytest -q courses/crash-course-kit/examples/record-validation/lab/tests --variant starter
uv run --locked pytest -q courses/crash-course-kit/examples/record-validation/lab/tests --variant solution
```

The untouched starter passes its import smoke test and fails seven behavior checks. Complete the function, then rerun the same checks until they pass. The reference solution passes all eight tests. [Pytest parametrization](https://docs.pytest.org/en/stable/how-to/parametrize.html) applies the contract to different inputs without duplicating the implementation.

The root test command checks the shared loading infrastructure only. It does not silently run reference solutions or claim all future course labs pass. Run each authored lab with its documented path and variant. Independent exercise failures must remain visible.

## Use a notebook and the same Python modules

Select the root `.venv` interpreter in your notebook editor. Start inside this repository so the helper can find fixtures. The learner notebook explicitly imports the starter, and the reference notebook explicitly imports the solution. Neither copies application logic into cells or modifies the module search path.

For a fresh-kernel execution check:

```bash
uv run --locked crash-course notebook courses/crash-course-kit/examples/record-validation/lab/walkthrough.ipynb
uv run --locked crash-course notebook courses/crash-course-kit/examples/record-validation/lab/solution/walkthrough.ipynb
```

The tool uses [NBClient](https://nbclient.readthedocs.io/en/latest/client.html) with a private kernel specification pointing to the running project interpreter. It executes cells in order, stops on cell errors, and writes the executed copy under `.crash-course-artifacts/notebooks/`. Authored notebooks remain unchanged. Do not use notebook success alone as proof that the independent Python task is complete.

Notebook files committed to Git contain no outputs or execution counts. `setup-filter` configures a local Git clean filter scoped by `.gitattributes` to the kit and three crash courses. It leaves local working-copy outputs intact. Run setup once per clone after environment synchronization.

The clean filter uses the prepared environment without synchronizing it during staging. This preserves any selected course dependency groups. If the environment is missing, synchronize it before staging rather than installing packages through a Git filter.

```bash
uv run --locked crash-course check-notebooks
git add courses/crash-course-kit/examples/record-validation/lab/walkthrough.ipynb
git add courses/crash-course-kit/examples/record-validation/lab/solution/walkthrough.ipynb
uv run --locked crash-course check-notebooks --staged
```

The first check inspects authored files on disk. The staged check reads Git's index, which is the version that would be committed. Local executed copies stay ignored. Do not use a pre-commit hook that erases outputs from the working copy.

After changing a Python exercise, restart the notebook kernel and run all cells again. Confirm the selected module path. A previously loaded module and its old exception classes can remain in kernel memory even after the file changes on disk.

## Build and inspect theory exports

Each theory lesson has a maintained `README.md`, a generated `lesson.html`, and a coverage manifest. Apply the repository's course-content skill, preserve the approved reading frame, and run its renderer from the repository root:

```bash
uv run --locked python .agents/skills/course-content/standalone/scripts/build_site.py courses/crash-course-kit/examples/record-validation/theory/README.md courses/crash-course-kit/examples/record-validation/theory/lesson.html
uv run --locked python .agents/skills/course-content/scripts/validate_lesson.py courses/crash-course-kit/examples/record-validation/theory/README.md courses/crash-course-kit/examples/record-validation/theory/lesson.html courses/crash-course-kit/examples/record-validation/theory/lesson.manifest.json
```

The renderer also requires Node.js, Chrome/Chromium, and its cached diagram/font dependencies. Its approved dependency bootstrap uses its own cache. Browser verification is an authoring requirement, separate from Python setup. Report missing browser prerequisites rather than describing an unrendered file as verified. Keep audit reports and screenshots under `.website_spec/`.

See the [authoring contract](AUTHORING.md) for session files, template use, and release checks.

## Pilot session dependency groups

The Docker pilot uses `uv sync --locked --group docker`. The integrations pilot uses `uv sync --locked --group integrations`. Ingestion uses the base environment. For authoring checks spanning all three, select both groups. Use the same group flags with `uv run` so exact synchronization does not remove a dependency needed by the chosen lab. These remain groups in one root environment, not separate session environments.
