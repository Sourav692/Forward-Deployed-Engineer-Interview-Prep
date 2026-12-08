# D04 hands-on lab

This session covers D04-A/B. Allow 150 minutes provisionally, excluding setup/downloads. Required shutdown/resource additions may require a longer measured allowance. Read [theory](../theory/README.md) or [offline HTML](../theory/lesson.html). A self-contained API/database/cache checkpoint is supplied, so no other course or prior solution is required. Commands run from the repository root.

## Inspect the base and selected overlay

```bash
uv sync --locked --group docker
docker compose version
uv run --locked --group docker pytest -q courses/docker-for-ai-engineers/sessions/04-compose-operations/lab/tests --variant starter -m smoke
```

The complete `compose.yaml` holds the supplied services. The selected `starter/compose.yaml` is a deliberately wrong override. Read both before changing them. Implement call-time PGHOST/CACHE_HOST selection in `starter/exercise.py`, preserving alias defaults and the supplied cache key. Implement `delay_seconds(value)`: accept finite numeric delays from 0 through 10 inclusive, reject booleans/strings/nonfinite/out-of-range inputs with `ValueError`, and return the seconds as a float.

Then independently fix the selected YAML: postgres and redis startup conditions must be service_healthy. The API health probe must use `/ready`. PGHOST must be postgres. The base supplies the remaining eight design decisions, and Python unit checks do not replace inspecting the effective Compose configuration.

```bash
uv run --locked --group docker pytest -q courses/docker-for-ai-engineers/sessions/04-compose-operations/lab/tests --variant starter
uv run --locked --group docker python courses/docker-for-ai-engineers/sessions/04-compose-operations/lab/runtime.py config --variant starter
uv run --locked --group docker python courses/docker-for-ai-engineers/sessions/04-compose-operations/lab/runtime.py start --variant starter
```

The runtime uses `--project-directory` pointing to this lab, base plus selected override and project cc05-d04. Relative fixture/env paths resolve from that project directory. Build context is the repository root. CC05_VARIANT/PORT/VOLUME/TTL are interpolation inputs. `.env.example` injects local demonstration credentials. The API environment uses postgres/redis internal service names. Do not print full rendered config when real credentials are present.

## Preserve the external database volume

The default external volume is the labelled D03 cc03-d03-pgdata. If absent the helper creates that lab-owned volume. If another database is using it, the helper stops with an explanation rather than attaching a second server. Stop the previous lab using its own cleanup command. Existing credentials must match those used to initialize the cluster. Do not delete the volume to fix an authentication mismatch.

For an isolated experiment choose `--volume cc05-d04-your-suffix`. The prefix restriction prevents accidentally managing unrelated volumes. Ordinary stop/down preserves the external volume. Deleting one is a separate destructive action and is not part of routine work.

## Operate and inspect the services

```bash
curl http://127.0.0.1:18804/health
curl http://127.0.0.1:18804/ready
curl http://127.0.0.1:18804/documents
curl -X POST http://127.0.0.1:18804/ask -H 'Content-Type: application/json' -d '{"question":"What is Docker Compose?"}'
uv run --locked --group docker python courses/docker-for-ai-engineers/sessions/04-compose-operations/lab/runtime.py smoke --variant starter
```

The host smoke uses only Python's standard HTTP/JSON libraries. The environment group is selected because the shared project owns all commands. The probe itself needs no HTTP client package. The normal teaching TTL is 60 seconds in YAML. The runtime explicitly selects two seconds for short checks. A cold-cache assertion first clears only this dedicated labelled Redis cache, never database history.

For direct inspection, use this prefix plus an operation:

```bash
docker compose --project-directory courses/docker-for-ai-engineers/sessions/04-compose-operations/lab -p cc05-d04 -f courses/docker-for-ai-engineers/sessions/04-compose-operations/lab/compose.yaml -f courses/docker-for-ai-engineers/sessions/04-compose-operations/lab/starter/compose.yaml ps -a
```

Set `CC05_VARIANT=starter` when using direct Compose commands after completing the starter. Replace `ps -a` with `logs api`, `exec api sh`, `exec redis redis-cli PING`, `exec postgres psql -U aiuser -d aidb`, or `run --rm --no-deps api python --version`. For a one-off keyword answer, append `run --rm --no-deps -w /workspace/courses/docker-for-ai-engineers/sessions/04-compose-operations/lab api python -m app.assistant --question "What is Redis?" --document /data/knowledge.txt` to that Compose prefix. This sets the package working directory explicitly and reads the mounted facts. The normal Uvicorn application directory is likewise explicit.

Build/recreate with `up -d --build api`. Use `build api` then `up -d --no-deps api` when appropriate. `restart api` does not rebuild or apply env-file edits. Fixed host port 18804 prevents two replicas binding that same address. Discuss an internal reverse proxy instead of trying to claim load balancing from a scale flag.

## Verify failure, shutdown and resource behavior

```bash
uv run --locked --group docker python courses/docker-for-ai-engineers/sessions/04-compose-operations/lab/runtime.py verify --variant starter
```

The helper validates effective service health/volume/port policy, builds and starts, checks DNS, cold/hit cache behavior and explicit short-TTL expiry, records committed rows through down/up, stops Redis to compare liveness with readiness, restores it, observes an identifiable PostgreSQL connection during a two-second slow request, stops API gracefully, requires the response/history outcome and zero remaining slow connections, restarts API, then runs an isolated constrained resource service. It verifies non-root UID and the read-only mount too. It finally removes labelled project containers/network while preserving the volume.

The `/slow-ask?delay=2` fixture and resource service are authored additions. The API has a six-second graceful timeout and ten-second container stop grace period. Completion is verified only for a request that fits those bounds. Longer work may be cancelled. Forced kills cannot rely on Python cleanup. Do not infer universal request completion from one graceful trace.

The diagnostics-profile service has a 64 MiB limit, no restart loop and a larger announced allocation. Capture logs, a resource observation, engine OOMKilled and exit status 137 before diagnosing memory pressure. Exit status alone is insufficient. No database is memory-stressed in this fixture.

## Independent failure and production discussion

Reproduce at least four of these source failures on your dedicated lab, restore edits and rerun checks: service_started instead of healthy. Obsolete day3-postgres hostname. Absent external volume. Healthcheck `/missing`. Changed init credentials on old volume. Changed source with restart only. Fixed-port replica collision. Redis outage. Use config, DNS, logs and health history to identify the boundary before changing code. The theoretical failure table and separate key explain all eight. The automated runtime covers the production-state/shutdown/resource cases, not every manual YAML mutation.

Propose production image provenance, secrets, backup/restore tests, readiness routing, logs/monitoring, cache invalidation, resource controls and recovery policy based on these observations. Queue/worker implementation is optional future material, not a missing fifth core lesson.

## Completion and cleanup

- [ ] Pass twelve selected starter checks and inspect effective YAML.
- [ ] Demonstrate service DNS, external persistence and dependency recovery.
- [ ] Show graceful response/commit/connection cleanup and explain timeout limits.
- [ ] Diagnose constrained memory from logs, metrics, OOM state and exit status.
- [ ] Complete [interview practice](../interview/questions.md) and the [capstone](../../../capstone/README.md).

```bash
uv run --locked --group docker python courses/docker-for-ai-engineers/sessions/04-compose-operations/lab/runtime.py stop --variant starter
```

After Python edits restart the notebook kernel and run all cells. [Hints](hints.md) precede the [reference](solution/README.md). Keep executed notebook copies and personal results under ignored artifacts.
