---
title: "Build a Python application image"
subtitle: "Separate build inputs, runtime settings and the containers already running."
track: Engineering crash courses
module_group: Docker for AI Engineers
module_code: D02
module_name: Build a Python application image
lesson: 1
lessons: ["Build a Python application image"]
level: intermediate
reading_time: "12 min"
source: "Docker for AI Engineers source; expanded course checkpoint"
author: Sourav Banerjee
last_updated: "8 December 2026"
tags: [Docker, Python, operations]
---

## The image tag changed but the server did not

An engineer edits the application version, rebuilds an image and restarts an existing container. The endpoint still reports the old version. A tag names an image. Changing that tag does not rewrite the filesystem of a container already created from an earlier image. Recreate the container to adopt the new build.

This session replaces the standard-library server with a supplied FastAPI checkpoint and packages the assistant. The application still performs keyword matching with no external model or service. The source's dependencies are expressed in the repository's locked docker group rather than a second hand-maintained requirements file.

> **What you'll learn**
>
> - Explain the build context, Dockerfile instructions and reusable layers.
> - Run two non-root containers from one packaged application image.
> - Diagnose import, file, interface and stale-image failures using build/runtime evidence.

The [lab](../lab/README.md) provides selected Python and Dockerfile starters, a separate reference and a notebook that imports the same launch contract. Durations remain provisional. Measured learner timing can be added later.

## Compare live development with packaged execution

During development a mounted source directory can be read by a temporary runtime. Changes on the host may become visible to that runtime, although a Python process can still retain imported code until reload or restart. Installing dependencies every time a disposable container starts is convenient for exploration but makes startup depend on a package index and repeated installation.

Figure 1 shows that development relationship. A local development command is not the packaged release artifact.

```mermaid
flowchart LR
    H["Host source"] -->|Bind mount| R["Temporary runtime"]
    D["Dependency installation"] --> R
    R -->|Serve| C["Host client"]
```

*Figure 1: The development runtime depends on host files and an explicit environment setup.*

In the packaged approach, a build copies selected application files and the locked environment into image layers. Figure 2 shows the separate build and run phases. New containers receive the packaged content. Ordinary host edits do not change that content.

```mermaid
flowchart LR
    B["Filtered build context"] -->|Build instructions| I["Application image"]
    I -->|Create instance| A["Container one"]
    I -->|Create instance| C["Container two"]
```

*Figure 2: One image can create independent instances with separate runtime state and host-port mappings.*

Use the same question in both approaches and compare where the facts came from. Neither approach implies a database, a cache or persisted history yet. Those dependencies arrive in D03.

## Read the Dockerfile as a sequence of boundaries

The **build context** is the set of files made available to the builder. A Dockerfile path chooses instructions. It does not automatically change the context root. This repository's build context is the repository root so the locked environment and shared exercise loader are available.

| Instruction | Boundary or effect | Common misconception |
| --- | --- | --- |
| `FROM` | Choose the base image | A tag is not an immutable digest |
| `WORKDIR` | Set a working directory | It does not copy application files |
| `COPY` | Include context files in image layers | Host edits are not subsequently live |
| `RUN` | Execute during the build | It is not the container startup command |
| `ENV` | Set image/runtime defaults | It is not a secret store |
| `USER` | Select the runtime identity | A non-root user still needs usable paths |
| `EXPOSE` | Document an internal port | It does not publish a host port |
| `CMD` | Supply the default startup command | Existing containers do not adopt a new CMD |
| `ENTRYPOINT` | Choose an executable receiving arguments | Shell wrappers can interfere with signals |

*Table 1: Build-time instructions and runtime defaults have different lifecycles.*

The supplied launcher replaces itself with the Uvicorn process using an exec operation. The selected import target identifies the application module and object. A filesystem path to main.py is not the same contract. The working directory and application directory must allow the package imports to resolve. The server listens on all container interfaces, while each host publication remains loopback-only.

The image runs as user 10001. The lab verifies that identity and a rejected write to a protected application directory. A required writable output path needs deliberate ownership or a separate mount. Running everything as root hides the diagnosis and expands the process's authority.

## Put stable dependency inputs before source

Docker can reuse a build step when its instruction and relevant inputs match cached work. Copying dependency metadata before application code often lets a source-only edit reuse dependency installation. A changed dependency specification no longer matches the initial installation inputs. If that full input contract already exists elsewhere in the builder cache, Docker can reuse that matching layer. A change from the previous build does not guarantee another network installation.

The exercise copies pyproject.toml, the lockfile and shared loader source before synchronizing the docker group. Those are actual build inputs. Changes to the loader can also invalidate that layer. The image then copies the application checkpoint. A package-manager download cache is different from the builder's reuse of a completed layer.

Table 2 predicts what to inspect, not a promised speedup. The helper records logs for unchanged, source-changed and dependency-changed builds in an isolated temporary context.

| Experiment | Expected evidence to seek | What it does not prove |
| --- | --- | --- |
| Unchanged rebuild | Reused build steps where cache exists | Identical time on every machine |
| Change packaged version file | Application copy/build changes, old instance unchanged | A live source mount |
| Change dependency declaration and lock | Initial dependency inputs no longer match; a different matching cached layer may be reused | A benefit from adding unused packages |
| Restart the old instance | It still reports its original packaged version | Adoption of a newly tagged image |
| Recreate using the new image | New endpoint version | Recovery from every runtime failure |

*Table 2: Layer reuse and container replacement are independently observable.*

The dependency experiment adds HTTPX only inside the temporary demonstration context and regenerates that context's lockfile. It does not silently change the course's production environment. The returned image size is an observed byte count for that build and architecture, not a universal size or a baseline benchmark.

## Keep secrets outside the context and history

A build-ignore file controls what the builder receives. A Git ignore file controls normally untracked files in version control. Neither removes a secret already committed, included in an old image layer or exposed in a log. Adding a secret in one layer and deleting it later is not a safe erasure strategy.

The selected Dockerfile-specific ignore file allows only dependency metadata, the shared loader and this checkpoint's application/fixture/selected modules. A fictional secret sentinel is placed in an isolated test context and must not appear inside the resulting image. Environment files, keys, local environments, notebook outputs and caches stay outside the application context.

The uv bootstrap is versioned and dependencies are locked, but the base image tag and external registries remain mutable inputs. Stronger release reproducibility would also pin verified image digests, retain provenance and review upgrades. Those are production proposals rather than claims established by this local lab.

## Trace a packaged request

The FastAPI checkpoint accepts a bounded question string, lists the document facts and reports health/version. Its ask response retains the source filename and keyword answer. A missing knowledge file produces an explicit unavailable response rather than a misleading empty result. Framework validation rejects malformed request shapes. Whitespace-only strings are not separately rejected by the source's length-only model.

Swagger is a development inspection tool, not proof that the API is secure or ready for production. The lab opens it locally and uses a host smoke request to compare the two independently published containers. One instance can be replaced while the other continues serving its original image.

## Diagnose the failed boundary

A wrong Uvicorn import target fails startup and belongs in logs. A missing copied fixture can leave health successful while ask fails. A server bound to container loopback is different from an occupied host port. A wrong context causes missing COPY inputs at build time. Stale image content requires rebuilding and recreating. A restart alone cannot copy changed source into an existing instance.

Use the supplied failure table, image history, targeted inspection and a shell entrypoint override. Avoid sharing full environment inspection output. Finish the lab by starting two containers, querying different endpoints, recording the image size and explaining why they share an image but not a lifecycle. Then attempt the [interview prompts](../interview/questions.md) before the separate key.

## Check your reasoning

<details><summary>Why can a source edit preserve the dependency layer?</summary><p>If the dependency installation instruction and its prior input layers are unchanged, the builder can reuse that completed step. Copying source later keeps a source-only change from becoming an earlier dependency input.</p></details>
<details><summary>Why does an endpoint still report the old version after restart?</summary><p>The container retains the image content it was created with. Build the new image and recreate the instance using it; restarting the old instance does not adopt the new tag.</p></details>
<details><summary>Does a Git ignore rule protect a Docker build?</summary><p>No. Build context filtering needs its own ignore rules. Neither ignore mechanism retroactively erases a secret from earlier commits, image layers or logs.</p></details>

## References

Adapted from Day 2 of the [local source](../../../../../crash_courses/Docker_AI_Engineer_Days_1-4.md), DS-013 through DS-020. The root lock/group, non-root identity, explicit selector, isolated rebuild experiments and measured image-size check are additions. The [lab and notebook](../lab/README.md) contain executable commands.

Primary references checked 8 December 2026: [Dockerfile reference](https://docs.docker.com/reference/dockerfile/), [build cache invalidation](https://docs.docker.com/build/cache/invalidation/), [uv in Docker](https://docs.astral.sh/uv/guides/integration/docker/) and [FastAPI containers](https://fastapi.tiangolo.com/deployment/docker/).
