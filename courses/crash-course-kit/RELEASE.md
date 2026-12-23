# Offline release of the engineering crash courses

The release archive holds three courses, an optional combined project and the shared kit. It needs no website or account. Everything needed to study, run the labs and check your answers is inside.

| Course | Sessions | Provisional budget |
| --- | --- | --- |
| [Docker for AI Engineers](../docker-for-ai-engineers/README.md) | D01–D04, capstone, interview pack | 11.5 hours |
| [Resilient API Integrations with Python](../resilient-api-integrations/README.md) | Four phases, seven core notebooks, two optional extensions | Self-paced; timing unmeasured |
| [Messy Data Ingestion](../messy-data-ingestion/README.md) | I01–I06, capstone, interview pack | 10 hours |
| [Combined project](../combined-project/README.md) (optional) | Tickets to answers, across all three | 2–3 hours |

The budgets are authored estimates, not measured learning times. Take the courses in any order. Do the combined project last, after the three capstones.

## What the archive contains

The integrations course's default route is notebook-first. It includes setup, seven core learner/reference pairs, two optional extension pairs, generated prerequisite modules, and a fresh-kernel verifier. Its old six-session files remain for deeper reading and the combined project's importable interface.

- 16 theory lessons, each as Markdown (`theory/README.md`) and a self-contained HTML page (`theory/lesson.html`) with a source manifest. The HTML pages embed their fonts, styles and diagrams. They work offline, and they work with scripting turned off.
- For every session: a lab with a starter, a separate reference solution, tests, and a learner notebook with a reference notebook.
- For every course: an independent capstone, practice cards, an interview pack with a cumulative mock, a rubric, changed-requirement and code-review exercises, and blank timing templates.
- The original course sources that the lessons cite, in `crash_courses/`.
- `pyproject.toml` and `uv.lock`, which pin every Python dependency, and `.python-version` (3.12).
- `SHA256SUMS`, with a checksum for every file, and `BUILD-INFO.json`, which names the version and source commit.

## Check the archive

Each archive comes with a `.sha256` file. Before extracting, check that the archive matches it:

```bash
shasum -a 256 -c fde-crash-courses-<version>-<commit>.tar.gz.sha256
```

After extracting, check every file from the archive folder:

```bash
shasum -a 256 -c SHA256SUMS
```

On Linux, use `sha256sum -c` instead of `shasum -a 256 -c`.

## Set up

Install [uv](https://docs.astral.sh/uv/getting-started/installation/), then run these commands from the extracted folder:

```bash
uv sync --locked --group docker --group integrations
uv run --locked crash-course doctor
```

The first `uv sync` downloads Python 3.12 and the locked packages, so it needs the network once. After that, every command in the courses runs offline. To set up another folder with no network, add `--offline` to `uv sync`. uv then installs from its local cache.

Then follow each course's `SETUP.md`. Use the `--group` options that setup names. The Docker course needs Docker Engine with Compose. Its first run pulls `python:3.12-slim`, `postgres:17`, `redis:7-alpine` and `nginx:alpine`. Pull them once while online, and the labs then run offline.

`crash-course setup-filter` and `check-notebooks --staged` keep notebook outputs out of Git. They need a Git repository, so skip them in an extracted archive unless you put the folder under Git.

## Where it has been checked

The release was checked on macOS arm64 with Docker Desktop (Linux arm64 containers). Linux and Windows/WSL hosts and amd64 images are unverified. No learner timings or readiness results are included. The rubric thresholds are uncalibrated. Record your own results with each course's `MEASUREMENTS.md`.

## Release checklist (maintainers)

Build the archive from committed work only. The build reads `HEAD`, not the working tree.

1. On a clean checkout of the release commit, run `uv sync --locked --group docker --group integrations` and `crash-course doctor`.
2. Run every session's solution tests. Run the starter smoke tests. Check that each untouched starter fails its exercise tests.
3. Run each capstone and the combined project with the solution and with the starter. The solution must pass and the starter must fail.
4. Run every notebook from a fresh kernel with `crash-course notebook`, and run `crash-course check-notebooks`.
5. Rebuild every theory lesson from its Markdown. The rebuilt HTML must match the committed file.
6. Build and verify the archive:

   ```bash
   uv run --locked python courses/crash-course-kit/release.py build
   uv run --locked python courses/crash-course-kit/release.py verify .crash-course-artifacts/release/<name>.tar.gz
   ```

   `build` fails on a relative link that points outside the archive. `verify` checks the archive checksum, every file checksum and the links again.
7. Extract the archive into a new folder outside the repository. Run setup and step 2 there, then delete the folder.

The `Crash courses` CI workflow runs steps 1, 2 and 6 on every pull request that changes these courses. It also executes the integrations solution notebooks, learner smoke notebooks, and extended capstone in fresh kernels. Other courses' notebook runs, Docker assessments, and theory browser checks remain manual. Building the same commit twice gives byte-identical archives.
