# Docker capstone: operate the document assistant

Build an image and Compose configuration for the supplied self-contained D04 application checkpoint. Start from `starter/`, with the root dependency metadata, application/fixture files and restrictive ignore checkpoint available. Keep `solution/` closed during an independent attempt. Python application logic is supplied; the independent deliverables are a Dockerfile and complete Compose service configuration, not another course's solution.

## Requirements

Use root build context, the locked docker group and selected checkpoint paths. Run API as UID 10001 with exec-form signal delivery. Publish only API host loopback port 18804 to internal8000. Keep PostgreSQL17/Redis7 internal, supply environment values and correct service DNS, mount the six facts read-only, and use an explicitly external named database volume. Require healthy startup probes and API readiness, ten-second stop grace and the server's six-second graceful budget. Include the separate diagnostics-profile 64 MiB/no-restart resource probe so its allocation failure is observable without stressing the database. Expose cache TTL through `${CC05_TTL:-60}` so the evaluator can explicitly select a short expiration test while normal use remains 60 seconds. Use fde.lab=cc05-d04 labels on all services so the helper can safely distinguish its resources.

The candidate build recipe is `capstone/starter/Dockerfile`; put that path in the candidate Compose build section. The runtime resolves relative paths using the D04 lab as project directory. Its application source is `courses/docker-for-ai-engineers/sessions/04-compose-operations/lab/`; the checkpoint defaults to the explicitly selected application solution. Do not change test expectations or replace a missing candidate config with the reference.

## Acceptance

```bash
uv run --locked --group docker python courses/docker-for-ai-engineers/capstone/verify.py --variant starter
```

The untouched candidate is incomplete and fails configuration validation before services start. A completed candidate must pass effective service/port/volume policy, real HTTP/caching/history/DNS, database persistence through recreation, dependency failure/recovery, in-flight graceful response/commit/connection cleanup, non-root/readonly permissions and the isolated OOM diagnosis. The evaluator selects the candidate's complete Compose file alone, not the already-correct D04 base. A separate project and volume isolate the capstone from D04.

Keep logs, first failures, repairs, your Dockerfile/Compose diff and a two-minute explanation of architecture, failure behavior, tests and limits. Add a changed host port or bounded shutdown requirement and show which configuration boundary changes. Record help and any reference exposure. Human completion times and readiness are not inferred from a reference run.

## Cleanup and limits

The evaluator removes only its labelled containers/network and preserves external volume cc05-d04-capstone. Do not prune or delete that volume during ordinary cleanup. Stop other labs through their own helpers. A volume is not a backup; request completion is proven only for the bounded fixture. Production secrets, proxy routing, image provenance, backups, authorization, pooling/migrations and recovery/monitoring remain proposals. No LLM, cloud or queue worker is part of this core capstone.

Compare the [separate reference](solution/README.md) after an attempt. Continue with the [cumulative mock](../interview/mock-interview.md) and [provisional rubric](../interview/rubric.md).

After all three capstones, the optional [combined project](../../combined-project/README.md) runs this course's work with the other two under one Compose project.
