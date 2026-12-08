# D03: networking and storage lab

Read the [theory](../theory/README.md) or [offline HTML](../theory/lesson.html). This pilot supplies the earlier assistant/image checkpoint, so D01/D02 completion is not required to run it. It covers D03-A and D03-B. Budget 180 minutes for the pilot, excluding first-time image downloads. This is a provisional allowance based on the source's longer session, not measured learner timing.

Run commands from the repository root. Complete the [shared setup](../../../../crash-course-kit/README.md). For this lab, synchronize the root docker dependency group:

```bash
uv sync --locked --group docker
uv run --locked --group docker crash-course doctor
docker version
```

Docker Desktop or another compatible local Docker runtime must be running. All input text and credentials here are fictional/local demonstration data. The helper uses labelled `cc03-d03` resources and refuses to manage a conflicting unlabelled resource.

## Inspect the checkpoint before fixing it

Open `walkthrough.ipynb` with the root environment. Inspect the six knowledge facts and the selected starter's database/cache hostnames. Sketch which network namespace receives each connection. The untouched notebook runs, but its localhost configuration is deliberately wrong for separate dependency containers.

```bash
uv run --locked --group docker pytest -q courses/docker-for-ai-engineers/sessions/03-networking-storage/lab/tests --variant starter -m smoke
uv run --locked --group docker pytest -q courses/docker-for-ai-engineers/sessions/03-networking-storage/lab/tests --variant starter
```

The smoke check passes and three behavior checks fail in the untouched starter. Fix `connection_hosts()` in `starter/exercise.py`: default to the source service aliases and honor `PGHOST` and `CACHE_HOST` overrides. Keep cache key behavior unchanged. Run the same checks again.

## Hostname function contract

`connection_hosts()` returns a dictionary with exactly the `postgres` and `redis` keys. Read the current process environment when the function is called. With the overrides absent, return `day3-postgres` and `day3-redis`. With `PGHOST` or `CACHE_HOST` present, use its value for that service. The exercise assumes any supplied override is a usable nonempty hostname. Tests change the environment between calls, so avoid capturing it once at module import.

The unit checks establish configuration selection. Live DNS, dependency readiness, mounted edits and persistence need the separate runtime observations below. Changing a hostname in a unit test does not create a matching Docker network alias. The runtime helper uses its fixed aliases and reads the checked-in demonstration `.env.example`. It does not automatically forward your terminal's overrides into the API container.

## Observe unpublished service discovery

This source-derived warm-up shows HTTP between containers without a host-published Nginx port. Create the labelled network only if it does not exist. If it already exists, inspect its label rather than creating another network with the same name.

```bash
docker network create --label fde.lab=cc03-d03 cc03-d03-net
docker network inspect cc03-d03-net
docker run -d --name cc03-d03-dns-demo --label fde.lab=cc03-d03 --network cc03-d03-net nginx:alpine
docker run --rm --network cc03-d03-net busybox:1.36 nslookup cc03-d03-dns-demo
docker run --rm --network cc03-d03-net busybox:1.36 wget -qO- http://cc03-d03-dns-demo
docker rm -f cc03-d03-dns-demo
```

Expect a varying internal IP and the Nginx page. If Nginx is still starting, inspect its logs and repeat the HTTP probe. The helper below reuses the labelled network.

## Build and run your selected implementation

The Dockerfile uses the repository root as build context, the locked docker dependency group, and the shared exercise loader. A Dockerfile-specific ignore file restricts the context to the files the image needs. The image runs as user 10001. Application code is copied, and document facts are bind-mounted read-only.

```bash
uv run --locked --group docker python courses/docker-for-ai-engineers/sessions/03-networking-storage/lab/runtime.py build
uv run --locked --group docker python courses/docker-for-ai-engineers/sessions/03-networking-storage/lab/runtime.py start --variant starter --ttl 2
docker logs cc03-d03-api
curl http://127.0.0.1:18803/health
curl http://127.0.0.1:18803/ready
```

The helper starts PostgreSQL 17 and Redis 7 on the bridge, attaches the named database volume, then starts the selected API variant. Only the API publishes a host port. The source aliases remain `day3-postgres` and `day3-redis`. The pilot's volume is `cc03-d03-pgdata`, deliberately separate from any original course volume.

With the hostname fix, readiness becomes successful. If you started an unchanged starter, startup eventually fails to connect. Diagnose the logs, complete the fix, rebuild the image, and run start again. Rebuilding is needed for code changes. Knowledge-file edits use the live mount and do not need a rebuild.

## Trace history, cache, and mounted data

```bash
curl -X POST http://127.0.0.1:18803/ask -H 'Content-Type: application/json' -d '{"question":"What is Docker Compose?"}'
curl -X POST http://127.0.0.1:18803/ask -H 'Content-Type: application/json' -d '{"question":"What is Docker Compose?"}'
curl http://127.0.0.1:18803/history
docker exec cc03-d03-postgres psql -U aiuser -d aidb -c 'SELECT id, question, cache_hit FROM question_history ORDER BY id DESC LIMIT 5;'
docker exec cc03-d03-redis redis-cli --scan --pattern 'answer:*'
```

Use a cold cache or a new question when distinguishing miss from hit. Repeat promptly with the two-second test TTL. The teaching default is 60 seconds when `--ttl` is omitted. Inspect one returned key with Redis TTL; expect remaining seconds or minus two after expiry.

Run the observable check after completing the starter:

```bash
uv run --locked --group docker python courses/docker-for-ai-engineers/sessions/03-networking-storage/lab/runtime.py verify
```

The check clears only the dedicated labelled lab cache, records a cold/hit pair, adds a temporary unique host fact, confirms the document endpoint sees it, observes a stale cached answer, then waits for expiry and verifies recomputation. It restores the fixture in a finally block. Docker Desktop file propagation is polled briefly rather than assuming a host write is visible in the VM at the same instant.

It also compares committed history before and after database-container replacement on the same volume. Finally, it stops Redis to compare liveness with readiness, restores Redis, and checks permission failures. Read the helper's Docker commands and explain each state change instead of treating its final JSON as sufficient understanding.

## Diagnose two different write failures

```bash
docker exec cc03-d03-api id
docker exec cc03-d03-api python -c "from pathlib import Path; Path('/protected/probe').write_text('denied')"
docker exec cc03-d03-api python -c "from pathlib import Path; Path('/data/probe').write_text('denied')"
docker exec cc03-d03-api python -c "from pathlib import Path; Path('/tmp/probe').write_text('allowed')"
```

The first write fails on ownership/permissions. The mounted directory rejects writes because the mount is read-only. The temporary path demonstrates a permitted output location. Do not fix either case by changing the application to run as root. For a real persistent output requirement, prepare a separate writable path and matching ownership.

## Failure drill and changed requirement

Use targeted network/name checks for a wrong alias, compare health and readiness during a dependency outage, and inspect the mount destination when packaged and live data differ. If database authentication fails, verify the credentials used to initialize the volume. Editing `POSTGRES_PASSWORD` or `POSTGRES_DB` in the example does not reinitialize an existing cluster. Restore the demonstration values or use an explicitly separate lab volume for that experiment. Avoid sharing full inspection output containing environment values.

Change the service names through the two environment overrides and rerun the unit contract. Explain which runtime aliases would also need changing. The independent task passes only when configuration remains explicit instead of hardcoding one successful container address.

Complete the [session interview prompts](../interview/questions.md), then compare the [separate answer key](../interview/answer-key.md). Use [hints](hints.md) before the [reference solution](solution/README.md).

## Reload Python changes in the notebook

After editing `starter/exercise.py`, restart the notebook kernel and run all cells from the top. An existing `exercise` variable still refers to the previously loaded module until the loading cell runs again. Check the printed selected path before interpreting results. Run the terminal tests with `--variant starter`. Successful notebook execution alone does not complete the independent task.

## Completion and cleanup

- [ ] Explain the host/API/database/cache address path.
- [ ] Pass the selected starter's four contract checks after the fix.
- [ ] Demonstrate internal DNS, cache hit/expiry/staleness, and a live mounted edit.
- [ ] Compare history before and after database recreation on the same volume.
- [ ] Explain the liveness/readiness split and both permission failures.
- [ ] State why a volume is not a backup and why the cache needs a production invalidation policy.

```bash
uv run --locked --group docker python courses/docker-for-ai-engineers/sessions/03-networking-storage/lab/runtime.py stop
docker volume inspect cc03-d03-pgdata
```

Stop preserves the database volume. Deleting `cc03-d03-pgdata` is a separate destructive reset and loses this lab's history. No broad prune command belongs in routine cleanup.
