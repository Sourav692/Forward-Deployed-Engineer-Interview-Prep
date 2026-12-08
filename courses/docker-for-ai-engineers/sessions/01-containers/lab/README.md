# D01 hands-on lab

This session covers D01-A/B. Allow 150 minutes provisionally, excluding setup/downloads. Read the [theory](../theory/README.md) or [offline HTML](../theory/lesson.html). All commands run from the repository root unless explicitly stated.

## Verify the runtime and inspect lifecycle

Complete the [shared setup](../../../../crash-course-kit/README.md), then run:

```bash
uv sync --locked --group docker
docker version
docker run --rm hello-world
docker run --rm python:3.12-slim python -c "import sys,platform; print(sys.version); print(platform.system())"
docker run --rm -it python:3.12-slim python
docker run --rm -it python:3.12-slim sh
```

In the REPL inspect the interpreter and Linux platform. In the shell inspect `pwd`, `ls`, `which python`, then exit. A missing CLI differs from a client that cannot reach its daemon. Use `docker ps -a`, logs and exit status to distinguish a successful one-off process from an intended server. Do not remove unrelated containers or listeners.

## Guided JSON checkpoint

Open `walkthrough.ipynb` with the root environment and inspect the valid question. Run the initial smoke check:

```bash
uv run --locked --group docker pytest -q courses/docker-for-ai-engineers/sessions/01-containers/lab/tests --variant starter -m smoke
```

Implement `parse_question(body)` in `starter/exercise.py`. Input is bytes containing 1–4096 bytes of UTF-8 JSON. Require an object with a nonempty, non-whitespace string `question`, return the original question string, and raise `ValueError` for size, decoding, shape or field errors. Unknown object fields are permitted. An array or null must not cause an accidental attribute error. First make the shape cases pass, then complete malformed/size boundaries without changing tests.

```bash
uv run --locked --group docker pytest -q courses/docker-for-ai-engineers/sessions/01-containers/lab/tests --variant starter
```

Run its command-line path from the lab directory with `python -m app.assistant --question "What is Docker Compose?"`, or mount that lab at /workspace and set the container working directory there. The runtime verifier executes that real container command.

The supplied `app/assistant.py` is the earlier source checkpoint: first best positive keyword overlap wins, ties retain the earlier fact, and no overlap returns a no-match message. It is not an LLM. Inspect the fact-per-line fixture and predict the Compose and Redis answers.

## Serve mounted code without building an image

```bash
uv run --locked --group docker python courses/docker-for-ai-engineers/sessions/01-containers/lab/runtime.py start --variant starter
curl http://127.0.0.1:18801/health
curl -X POST http://127.0.0.1:18801/ask -H 'Content-Type: application/json' -d '{"question":"What is Docker Compose?"}'
docker logs cc05-d01-api
docker exec cc05-d01-api ls /workspace/app
docker inspect --format '{{json .Mounts}}' cc05-d01-api
```

The helper's actual Docker command mounts this lab read-only at `/workspace`, sets that working directory, and runs `python -m app.server` from `python:3.12-slim`. It publishes host loopback 18801 to container 8000. The expected answer is `Docker Compose defines and runs multi-container applications.` Host fact edits are read on subsequent requests. Restore the six facts after experimenting.

Stop/start using `docker stop cc05-d01-api` and `docker start cc05-d01-api`. Inspect all-container state and repeat `/health`. Reusing an existing stopped name requires start/remove/a new name, not another blind run. Removing this container leaves the image and host source intact.

## Independent port and failure task

Change only the host mapping to port 9000, query `/ask`, inspect logs and stop/start without deleting source. If 9000 belongs to another process, choose an unused port and record that difference. The runtime accepts `--port` for start and `--challenge-port` for verification. It never stops another process to claim an example port.

Reproduce or explain each boundary: normal command exit. Name reuse. Occupied host port. Absent source mount/working directory. Wrong internal loopback bind. Missing document. A missing document returns 500 in this initial server, while invalid requests return 400. D02 uses the framework's 503 policy for missing knowledge. Keep that distinction explicit.

After completing the starter:

```bash
uv run --locked --group docker python courses/docker-for-ai-engineers/sessions/01-containers/lab/runtime.py verify --variant starter
```

This performs actual Python/Nginx lifecycle checks, HTTP/shape checks, a temporary host fact edit, port/name failures, wrong bind, missing source/data and the changed host port. It restores the fixture and removes only labelled lab containers in a finally block. `--challenge-port 19000` is an example alternative when 9000 is occupied. Nginx uses host port 18811 during this check. A port conflict on any chosen lab port is a diagnostic, not permission to remove its owner.

## Completion and cleanup

- [ ] Explain image/container/engine/kernel and normal process exit.
- [ ] Pass the starter's seventeen checks and reject arrays/null deliberately.
- [ ] Show host/internal port mapping and a live mounted edit.
- [ ] Distinguish and repair the six failure boundaries above.
- [ ] Complete the changed-port task and [interview prompts](../interview/questions.md).

```bash
uv run --locked --group docker python courses/docker-for-ai-engineers/sessions/01-containers/lab/runtime.py stop
```

This standard-library server is a local teaching checkpoint, not a hardened public service. See [hints](hints.md) before the separate reference.


After Python edits restart the notebook kernel and run all cells. Confirm the selected starter path before interpreting results.
