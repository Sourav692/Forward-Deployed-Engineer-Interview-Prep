---
title: "Operate the assistant with Compose"
subtitle: "Observe readiness, persistent history, shutdown and constrained failures."
track: Engineering crash courses
module_group: Docker for AI Engineers
module_code: D04
module_name: Operate the assistant with Compose
lesson: 1
lessons: ["Operate the assistant with Compose"]
level: intermediate
reading_time: "12 min"
source: "Docker for AI Engineers source; expanded course checkpoint"
author: Sourav Banerjee
last_updated: "8 December 2026"
tags: [Docker, Python, operations]
---

## All containers started but the request still failed

Compose starts the database process, then starts the API. The database is still initializing, so the first connection fails. Process startup and application readiness are different states. A declared dependency order is useful, but the application still needs a runtime failure policy.

D04 expresses the existing API, PostgreSQL and Redis checkpoint as Compose services. It supplies the earlier application so it can run independently. The source's default answer TTL remains 60 seconds. The short verification explicitly selects two seconds. Retrieval is still keyword matching, not an LLM or an embedding index.

> **What you'll learn**
>
> - Explain services, project DNS, health conditions and external storage.
> - Diagnose configuration, dependency and resource failures from evidence.
> - Observe an in-flight request and connection cleanup during graceful shutdown.

The [lab](../lab/README.md) has the full base YAML, selected starter/reference overrides, notebook and host smoke test. The [capstone](../../../capstone/README.md) asks for an independent image/Compose configuration. Learner time is unmeasured and may be recorded later.

## Map the manual stack to a project

Compose describes services and creates a project-scoped network. The API resolves dependencies by the service names postgres and redis, replacing D03's manually assigned aliases. Internal ports remain 5432 and 6379. Only the API needs a host publication.

Figure 1 preserves the source's topology. A [plain-text source diagram](../../../references/source-architecture.txt) is retained separately. Service configuration and volume ownership must agree with this request path.

```mermaid
flowchart TD
    C["Host client"] -->|Published API port| A["FastAPI"]
    A -->|postgres:5432| P["PostgreSQL"]
    A -->|redis:6379| R["Redis cache"]
    P -->|Committed history| V["External volume"]
    F["Host facts"] -->|Read-only mount| A
```

*Figure 1: Dependency traffic stays internal while history and host facts have separate storage owners.*

Build selects the application recipe and image. Ports define publication. Volumes connect application paths to host files or Docker-managed state. Restart policy concerns eligible container exits. It does not mean an unhealthy running process is automatically restarted, nor does it implement application-level recovery.

The existing D03 database volume is declared external by name. It must exist before Compose starts and retains initialized credentials. The helper creates the dedicated labelled volume only when absent and refuses to reuse it while another project's database is running. Do not attach one PostgreSQL data directory to two live database servers.

## Separate interpolation from service environment

Compose can substitute host or project environment values while resolving YAML. A service-level environment file injects values into the container. Those are different steps, even when similar variable names appear in both places.

The lab uses non-secret demonstration credentials in an example file, explicit API host overrides for the Compose service names and selected host/volume settings for the lab namespace. The database health command uses doubled dollar signs so the container shell expands its own database user and database name rather than Compose substituting host values too early.

| Design choice | Reason | Boundary |
| --- | --- | --- |
| No dependency host ports | API reaches services on its network | A host database client would need another route |
| Host API publication on loopback | Local exercise only | This is not authentication |
| External named database volume | Reuse committed D03 history | Volume existence and backups remain separate |
| Ephemeral Redis memory | Cache loss is allowed | Durable history belongs in PostgreSQL |
| Readiness endpoint in healthcheck | Check usable dependencies | Liveness is a separate basic HTTP endpoint |
| Doubled dollars in shell probe | Defer variable expansion | Compose and container shells differ |
| Service env file | Inject application configuration | It is not the interpolation file or secret management |
| Local-only credentials | Make the exercise reproducible | Production credentials require a different delivery policy |

*Table 1: The source's eight configuration decisions remain explicit.*

Validate quietly when handling environment values. A fully rendered configuration can print credentials. Editing initialization variables does not rotate a password in an already initialized database. Editing an API environment file requires recreating its container to apply the new environment.

## Trace startup and a later dependency outage

The long dependency condition waits for configured healthchecks during startup. Database and Redis health probes precede API creation, and the API's readiness probe checks both dependencies. A short-form started condition does not establish that usable state.

After startup, stop Redis. The API can still answer its liveness endpoint while readiness and cache-dependent requests fail. Compose dependency declarations do not continuously repair that application dependency. Restore Redis and observe readiness returning rather than assuming a restart policy handled it.

The checkpoint retains per-operation database connections, bounded connection/query timeouts and bounded startup attempts. It does not add pooling, migrations, production backoff or a cache-loss fallback. Those remain engineering proposals. The API deliberately treats a missing cache as unavailable rather than silently claiming graceful degradation.

## Recreate services without deleting their data

Record committed history before taking the project down. Start it again, wait for readiness and compare the retained rows. A newly running database process alone is not persistence evidence. The external volume survives ordinary project shutdown, but manually deleting it would destroy the lab data and a live volume is not a backup.

Code copied into an image needs build plus recreation. Restarting the old container does not adopt source or environment changes. A one-off service command uses the image/configuration without becoming the normal long-running server, and dependency suppression is appropriate only when the command does not need those dependencies.

A fixed host port also limits scaling. Two API replicas cannot both bind the same host address/port. A production proposal could put replicas on internal networking behind a reverse proxy. The course does not deploy that architecture. Inspect the resulting conflict rather than treating a scale flag as a load-balancing solution.

## Follow one request through graceful stop

The signal exercise is an authored addition. A bounded slow request opens an identifiable PostgreSQL connection, waits asynchronously, writes history and closes its connection. The helper observes the live connection before sending the stop signal. This makes request completion and cleanup independently checkable.

Figure 2 traces the tested successful path. The server's graceful timeout is shorter than the container's stop grace period, and the selected request delay fits within both. This is one controlled case, not a guarantee for every request duration or failure.

```mermaid
sequenceDiagram
    participant C as Client
    participant A as API
    participant P as PostgreSQL
    C->>A: Begin slow request
    A->>P: Open connection
    Note over A: Stop signal arrives
    A->>P: Commit history
    A->>P: Close connection
    A-->>C: Successful response
    Note over A: Process exits
```

*Figure 2: Completion, committed history, connection disappearance and process exit provide separate evidence.*

A request longer than the graceful budget may be cancelled or interrupted. Cleanup belongs in a finally path. Transactions also need commit/rollback semantics. A forced kill cannot rely on Python cleanup code running. The lab bounds the demonstration delay, verifies a successful in-flight response and confirms that no connection with its unique application name remains afterward. It records the actual exit status and does not claim every in-flight operation always completes.

## Diagnose a resource-constrained process

The separate diagnostic service runs only when its profile is selected. It has a 64 MiB memory limit and attempts a much larger allocation after announcing its intent. Collect its log, configured limit, resource observation, exit status and the engine's OOMKilled field before naming the cause.

An exit code of 137 alone is insufficient to prove an out-of-memory kill because other kill paths can produce the same code. The constrained fixture requires the engine's OOM evidence as well. The fixture is isolated from the database and has no restart loop. Raising limits blindly is not a memory investigation. Compare the intended allocation with the configured boundary and reproduce after a proposed change.

## Diagnose configuration failures from their boundaries

| Symptom | Inspect | Repair decision |
| --- | --- | --- |
| API starts before database readiness | Dependency condition and probes | Wait for configured health; retain runtime handling |
| Old manual hostname fails | Service DNS and API environment | Use postgres/redis in this project |
| External volume is absent | Exact external name and ownership | Restore the intended volume or create a separate lab volume |
| Basic endpoint works but healthcheck fails | Probe path/status and health history | Fix the readiness probe and recreate |
| Password rejected after an env edit | Existing cluster initialization | Restore demo values or change the database role deliberately |
| Restart keeps old application code | Image identity and packaged version | Build and recreate |
| Second replica cannot bind | Host publications | Change the architecture rather than sharing one fixed binding |
| Redis outage leaves health successful | Readiness and dependency errors | Restore the dependency; design runtime recovery separately |

*Table 2: All eight source failure cases remain separate diagnoses.*

Finish with the host smoke test, state comparison, shutdown trace and resource evidence. The final [production discussion](../../../interview/production-discussion.md) should name image delivery/provenance, secret management, backup/restore tests, monitoring, resource planning, authorization and recovery policies as proposed changes. The source's future queue/worker preview is optional future material, not a fifth implemented chapter.

Its questions ask how a pinned image digest is rolled back, why a fixed host port blocks a second published replica, and what a restore test proves that a retained volume cannot. The [remediation map](../../../interview/remediation.md) points each weak objective to a further lab or card exercise.

## Check your reasoning

<details><summary>Does a healthy startup condition guarantee recovery from a later Redis failure?</summary><p>No. It orders startup according to the configured probe. Observe the later failure and recovery separately; restart policy and application dependency handling are different mechanisms.</p></details>
<details><summary>What proves the slow database connection was cleaned up?</summary><p>Observe its unique application name before stopping, require the response/history outcome, then query active database connections afterward and inspect the cleanup log and process exit.</p></details>
<details><summary>Why inspect OOMKilled as well as exit code 137?</summary><p>The exit code indicates a kill-related termination but does not identify the cause by itself. Engine OOM state, limits, logs and resource evidence establish the constrained-memory diagnosis in this fixture.</p></details>

## References

Adapted from Day 4 and the consolidated review of the [local source](../../../../../crash_courses/Docker_AI_Engineer_Days_1-4.md), DS-030 through DS-042. The labelled project, selected overrides, bounded signal drill and isolated resource probe are additions. The [lab](../lab/README.md) contains the complete executable configuration and commands.

Primary references checked 8 December 2026: [Compose startup/shutdown order](https://docs.docker.com/compose/how-tos/startup-order/), [Compose services](https://docs.docker.com/reference/compose-file/services/), [external volumes](https://docs.docker.com/reference/compose-file/volumes/), [interpolation](https://docs.docker.com/compose/how-tos/environment-variables/variable-interpolation/) and [resource constraints](https://docs.docker.com/engine/containers/resource_constraints/).
