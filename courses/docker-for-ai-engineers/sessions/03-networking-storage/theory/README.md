---
title: "Connect containers and preserve the right state"
subtitle: "Trace service names, query history, cached answers, and mounted documents."
track: Engineering crash courses
module_group: Docker for AI Engineers
module_code: D03
module_name: Networking and storage
lesson: 1
lessons: ["Connect containers and preserve the right state"]
level: intermediate
reading_time: "12 min"
source: "Docker for AI Engineers source, Day 3; expanded pilot"
author: Sourav Banerjee
last_updated: "8 December 2026"
tags: [Docker, networking, persistence, caching]
---

## The database runs but the API cannot connect

PostgreSQL is running, but the document assistant cannot complete startup. The API was configured to connect to localhost, so it looked for a database inside its own network namespace instead of the database container.

A **network namespace** gives a container its own network interfaces and loopback address. The API's localhost and PostgreSQL's localhost refer to different places. A **user-defined bridge network** connects the containers and supplies name resolution between attached services. That connection makes a database reachable without publishing its port to the laptop.

> **What you'll learn**
>
> - Trace host-to-API and API-to-dependency traffic using the correct names and ports.
> - Compare bind-mounted documents, persistent database history, and temporary cache entries.
> - Diagnose stale answers, failed readiness, and permission failures from observable state.

This pilot supplies the earlier keyword assistant and image-building checkpoint so it can run independently. It performs deterministic word matching and makes no model call. The source's 60-second answer-cache policy remains the teaching default. The short automated expiration experiment explicitly uses two seconds.

## Follow the name from the caller's location

The host reaches a published API port. The API reaches PostgreSQL and Redis through names on their shared bridge. Figure 1 separates those two routes.

```mermaid
flowchart TD
    H["Host client"] -->|Published port| A["API container"]
    A -->|day3-postgres:5432| P["PostgreSQL"]
    A -->|day3-redis:6379| R["Redis"]
    P -->|Committed history| V["Named volume"]
```

*Figure 1: Only the API needs a host-facing port; dependency traffic stays on the bridge.*

The application uses the source's service names, while the pilot gives containers separate names under a dedicated lab namespace. A network alias connects each service name to its container. Addresses can change after recreation, so configure the name rather than copying an observed IP address.

Table 1 makes the caller's location explicit. Publishing a database port would create another host route, but the pilot does not need it.

| Caller | Target | Address decision |
|---|---|---|
| Laptop | API | Published loopback host port |
| API container | PostgreSQL | day3-postgres and its internal port |
| API container | Redis | day3-redis and its internal port |
| API container | Itself | Its own localhost |

*Table 1: A hostname is meaningful relative to the caller's network namespace.*

The **wrong-localhost failure** therefore needs network evidence, not a different database password. Inspect network membership and name resolution, then test the dependency's own readiness. A DNS failure, a refused connection, and rejected authentication identify different parts of the request path.

## Use a bind mount for the editable document

A **bind mount** exposes a host path inside the container. The pilot mounts its document directory read-only. Host edits become visible through that path without rebuilding the image, while the container cannot write back through the mount.

Figure 2 shows this host-backed relationship. The mounted directory overlays the directory at that container path, so packaged files at the same path can be hidden by the mount.

```mermaid
flowchart LR
    F["Host document"] -->|Read-only mount| M["Container document path"]
    M -->|Read facts| A["API"]
```

*Figure 2: The document's lifecycle belongs to the host path, and the API receives read-only access.*

Changing application code is a different operation. That code was copied into the image. Editing its host source does not change an already running container. Rebuild the image and recreate the API when changing the hostname-selection implementation. Keeping these two update paths separate prevents the **stale-image failure**.

Read-only access is also different from file ownership. A write can fail because a mount forbids writes or because the process user lacks permission on an otherwise writable path. The pilot runs the API as a non-root user and supplies a protected directory plus a writable temporary directory for comparing those cases.

## Use a named volume for committed history

A **named volume** is Docker-managed storage with a lifecycle separate from a container. PostgreSQL writes committed query history into that volume. Removing the database container and attaching the same volume to a replacement should retain those rows.

Figure 3 shows why container replacement and data deletion are separate actions. The reference check compares database row counts before and after replacement.

```mermaid
flowchart LR
    O["Old database container"] -->|Writes history| V["Named volume"]
    V -->|Read existing data| N["Replacement container"]
```

*Figure 3: The volume survives container replacement, but it remains a separate resource that can be deleted.*

The image used here is PostgreSQL 17 with the source's data-directory layout. Later major image versions may use different layouts. Initialization variables create the initial database on an empty data directory. Changing those variables does not rotate credentials or create a different database inside an existing cluster. Use an explicit database change or a separate lab volume for that experiment.

Table 2 compares the two storage choices and the cache. A persistent volume is not a backup: accidental deletion or bad writes still need a recovery strategy beyond the live data directory.

| State | Owner | Expected effect of container recreation |
|---|---|---|
| Document text | Host bind-mounted directory | Host file remains available |
| Committed history | PostgreSQL named volume | Rows remain when the same volume is reattached |
| Cached answers | Redis memory in this pilot | Cache loss is allowed |

*Table 2: Persistence is a deliberate choice for each kind of state.*

## Trace a cache hit and a stale answer

The API normalizes a question for a SHA-256 cache key, reads Redis, and computes a keyword answer on a miss. It stores the answer with a **time to live**, or TTL, which limits how long the entry remains usable. Every successful request also records history in PostgreSQL, including whether it used the cache.

Table 3 traces one illustrative question through a host document edit. The cache key does not include a document version in this teaching checkpoint.

| Event | Document path | Cache | Observable result |
|---|---|---|---|
| First question | Original facts | Miss | Compute answer and save history |
| Repeat question | Original facts | Hit | Reuse answer and save history |
| Host edits document | New fact visible | Existing entry unchanged | Document listing updates immediately |
| Repeat before expiry | New fact visible | Hit | Old answer can remain |
| Repeat after expiry | New fact visible | Miss | Recompute from the changed file |

*Table 3: A live mount updates the source view but does not automatically invalidate derived cache entries.*

This **stale-answer failure** is a consequence of the cache policy, not proof that the mount failed. Inspect the document endpoint, cache key, remaining TTL, and history together. Redis TTL reports remaining seconds, and a missing key reports minus two. The source's default expiration is 60 seconds. A later production design could include the document revision in the key or invalidate entries when content changes.

## Separate liveness from readiness

**Liveness** asks whether the API process can answer its basic health endpoint. **Readiness** asks whether this application's dependencies are usable for serving requests. Stopping Redis can leave the API's health endpoint successful while its readiness endpoint returns unavailable.

The source checkpoint creates a new PostgreSQL connection for each operation. This pilot adds bounded connection/query timeouts and an asynchronous startup wait while retaining that simple model. Production changes could include a connection pool, migrations, a cache-failure fallback, and explicit cache invalidation. Startup retries do not establish continuous recovery or replace an operational policy.

Table 4 connects source failure cases to the evidence that distinguishes them. The independent permission drill is an addition to the source.

| Symptom | Evidence to inspect | Decision |
|---|---|---|
| Database localhost fails | Caller namespace and configured hostname | Use the bridge service name |
| Cache name does not resolve | Alias and network membership | Correct the name or attachment |
| Password rejected | Initialized database credentials | Changing startup variables is insufficient |
| Health succeeds, readiness fails | Dependency probes and API logs | Restore the failed dependency |
| Mounted file differs from image | Mount destination and host file | Decide which source should be visible |
| Protected path rejects a write | Runtime user and path permissions | Use or prepare a writable output path |

*Table 4: The repair follows the failed boundary rather than a generic container restart.*

Environment values can appear in container inspection output. Use targeted diagnostics when sharing evidence. Ordinary lab cleanup removes the dedicated containers and network while preserving the database volume. Removing that volume is a separate data-deletion action.

## Check your reasoning

<details><summary>Why can the API reach PostgreSQL without a published database port?</summary><p>Both containers share a user-defined bridge, and the database has a resolvable network alias. The API uses the internal database port. Publishing is needed for a host route, which this connection does not use.</p></details>

<details><summary>The document listing changes but a repeated answer does not. What would you inspect?</summary><p>Inspect whether the request hit the cache, the cache key's relationship to document revisions, and its remaining TTL. A host edit changes the bind-mounted source, while an existing cached answer can remain until expiry.</p></details>

<details><summary>What proves history survived database replacement?</summary><p>Record the committed row count, recreate the database with the same named volume, wait for readiness, and compare the count. A running replacement container alone does not prove persistence, and a live volume does not prove backup coverage.</p></details>

## References

Adapted from Day 3 of the [local Docker source](../../../../../crash_courses/Docker_AI_Engineer_Days_1-4.md). The source owns the hostname, storage, cache, debugging, and cleanup progression. The supplied checkpoint, ownership-labelled runtime checks, bounded timeouts, and permission drill are pilot additions.

Primary references checked 8 December 2026: [Docker bridge networking](https://docs.docker.com/engine/network/drivers/bridge/), [Docker volumes](https://docs.docker.com/engine/storage/volumes/), [official PostgreSQL image notes](https://github.com/docker-library/docs/blob/master/postgres/README.md), and [Redis TTL](https://redis.io/docs/latest/commands/ttl/).
