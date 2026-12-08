# D02 hands-on lab

This session covers D02-A/B. Allow 150 minutes provisionally, excluding setup/downloads. This is not measured learner time. Read the [theory](../theory/README.md) or [offline HTML](../theory/lesson.html). The supplied FastAPI/keyword checkpoint means D01 completion is not required to run the lab. Commands run from the repository root.

## Inspect the supplied application

```bash
uv sync --locked --group docker
uv run --locked --group docker pytest -q courses/docker-for-ai-engineers/sessions/02-images/lab/tests --variant starter -m smoke
```

Open the learner notebook and inspect `app/main.py`, the question model (1–1000 characters), `/health`, `/documents`, `/ask`, source filename and missing-document behavior. The source's length-only model permits whitespace-only strings. This session preserves it rather than claiming stricter validation.

For a host development run, use the same locked environment:

```bash
uv run --locked --group docker python -m uvicorn app.main:app --app-dir courses/docker-for-ai-engineers/sessions/02-images/lab --host 127.0.0.1 --port 18802
```

Open `http://127.0.0.1:18802/docs`, call the endpoints in a second terminal, then stop with Ctrl+C before reusing that port. The original disposable development-container approach installed packages at startup. This repository uses a locked environment and keeps runtime installation out of the final image's startup.

## Guided launch contract and independent Dockerfile

Implement `launch_spec()` in `starter/exercise.py`: return `module='app.main:app'`, `host='0.0.0.0'`, integer `port=8000`. The supplied launcher execs Uvicorn with that contract. Then complete `starter/Dockerfile`: retain root-context dependency inputs before source, install the locked docker group during build, create a runtime user with UID/GID 10001, run as that user, document port 8000 and keep exec-form startup. Complete the Python task first, then justify the image recipe independently.

The Dockerfile-specific ignore file is already a restrictive checkpoint. Inspect it against a fictional `.env`/key before expanding it. Its allowlist excludes notebook outputs, tests, local environments and unrelated repository content. `.gitignore` and build filtering solve separate problems. Neither fixes a prior secret exposure.

```bash
uv run --locked --group docker pytest -q courses/docker-for-ai-engineers/sessions/02-images/lab/tests --variant starter
uv run --locked --group docker python courses/docker-for-ai-engineers/sessions/02-images/lab/runtime.py build --variant starter
uv run --locked --group docker python courses/docker-for-ai-engineers/sessions/02-images/lab/runtime.py start --variant starter
curl http://127.0.0.1:18802/health
```

Build context is the repository root, not the Dockerfile's directory. The helper chooses the selected variant's recipe explicitly. A passing Python launch contract does not certify USER, COPY inputs or a real listening process.

## Observe two instances and rebuild boundaries

After fixing both starter files:

```bash
uv run --locked --group docker python courses/docker-for-ai-engineers/sessions/02-images/lab/runtime.py verify --variant starter
```

The verifier uses a temporary copy of only this build context. It builds unchanged twice. Runs two independent containers on 18802/18812. Inspects UID, version, package behavior and protected writes. Excludes a fictional secret sentinel. Changes packaged version to d02-v2. Proves restart retains d02-v1 and recreation adopts d02-v2. Then changes dependency metadata, regenerates that temporary lock and proves the added HTTPX import. It records each build log and image history under `.crash-course-artifacts/docker-course/D02/`, including observed base, application and dependency-experiment image byte counts/IDs. Compare those sizes in the same architecture and note that they are image metadata, not per-container incremental disk usage. It restores no repository source because all experimental edits were isolated.

Read the CACHED/install/COPY lines in those logs. Compare which dependency inputs changed, not only final build time. Repeated runs may already have a matching cache for the experimental dependency set, so that changed contract can itself report CACHED. This does not mean the original inputs still matched. Base tags and uv bootstrap images still come from registries. Dependency locking does not pin those tags to immutable digests. Package-manager caching and Docker layer reuse are different mechanisms.

## Diagnose the six source failures

| Failure | Evidence and repair |
| --- | --- |
| Wrong startup/import target | Read logs and module layout; use the Uvicorn module/object target |
| Occupied host port | Inspect the listener and choose another host mapping |
| Health succeeds but ask is 503 | Inspect DOCUMENT_PATH and the copied fixture |
| Bound only to container loopback | Use the container interface and a separate host publication |
| Host edit leaves old code | Build and recreate; restart retains the old image |
| COPY input absent | Check the selected build context and ignore rules |

Inspect an installed package without assuming pip exists in the uv-managed environment: `docker exec cc05-d02-one python -c "from importlib.metadata import version; print(version('fastapi'))"`.

The verifier exercises wrong import and missing document explicitly. D01 already reproduces port/interface failures. For a failed startup, inspect `docker logs cc05-d02-one` and use an image shell entrypoint to inspect paths. Do not expose environment secrets in shared logs.

## Completion and cleanup

- [ ] Pass three selected starter checks and the real build/runtime verifier.
- [ ] Explain FROM/WORKDIR/COPY/RUN/ENV/USER/EXPOSE/CMD/ENTRYPOINT.
- [ ] Compare unchanged, source and dependency build logs.
- [ ] Explain and show non-root permissions, context filtering and measured image size.
- [ ] Run two image instances and finish [interview practice](../interview/questions.md).

```bash
uv run --locked --group docker python courses/docker-for-ai-engineers/sessions/02-images/lab/runtime.py stop
```

Images and logs remain for inspection. No image pruning occurs. [Hints](hints.md) and [the separate reference](solution/README.md) are available after an attempt.


After Python edits restart the notebook kernel and run all cells. Confirm the selected starter path before interpreting results.
