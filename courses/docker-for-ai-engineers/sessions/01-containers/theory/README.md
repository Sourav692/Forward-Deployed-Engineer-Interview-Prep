---
title: "Run a Python service inside a container"
subtitle: "Follow the process, published port and mounted file before building an image."
track: Engineering crash courses
module_group: Docker for AI Engineers
module_code: D01
module_name: Run a Python service inside a container
lesson: 1
lessons: ["Run a Python service inside a container"]
level: intermediate
reading_time: "12 min"
source: "Docker for AI Engineers source; expanded course checkpoint"
author: Sourav Banerjee
last_updated: "8 December 2026"
tags: [Docker, Python, operations]
---

## The container disappeared but the image remains

A Python command prints Done and exits. It vanishes from the running-container list, so an engineer assumes Docker deleted the program. The process finished normally. Without automatic removal, the stopped container still has an exit status and logs, while the image remains a separate reusable object.

An **image** packages a filesystem and runtime defaults. A **container** is an instance with its own process lifecycle and writable layer. The **engine** manages those instances. A **registry** distributes images. A Dockerfile describes how an image is built, which is the next session's work.

> **What you'll learn**
>
> - Distinguish images, running and stopped containers, and the engine.
> - Trace a published HTTP request and a read-only bind mount.
> - Diagnose normal exits, missing files, port conflicts and invalid requests.

The course's document assistant uses keyword overlap against six fictional facts. It makes no model call and needs no external API key. All session budgets and reading times are estimates until a learner measures them. The [lab](../lab/README.md) supplies runnable Python and separates starter code from the reference.

## Follow the engine and process lifecycle

Containers generally share the kernel of their Linux host. Docker Desktop on this course's macOS setup runs Linux containers in a Linux VM, which is why Python reports Linux inside the container. Isolation is not a claim that every container has a separate kernel or a production security boundary.

Figure 1 separates creating an instance from controlling its process. Starting a stopped container reuses that instance. Running an image creates another instance.

```mermaid
flowchart LR
    I["Image"] -->|Run| C["Running container"]
    C -->|Process exits| S["Stopped container"]
    S -->|Start| C
```

*Figure 1: Removing an instance does not remove the image that created it.*

An interactive terminal attaches input and a terminal to a process. Detached mode leaves it running in the background. Automatic removal deletes the instance after exit, so it is useful for disposable Python commands but hides the stopped-container evidence needed in a lifecycle exercise.

Table 1 names the evidence rather than treating every disappearance as a crash.

| Observation | Inspect | Interpretation |
| --- | --- | --- |
| Not in the running list | All containers, logs and exit status | A normal process exit can be successful |
| Name already exists | Running and stopped instances | Start, remove or choose a new name deliberately |
| Cannot reach the daemon | Runtime state and CLI context | The client alone is not a running engine |
| CLI not found | Installation and shell path | Resolve setup before debugging application code |

*Table 1: The lifecycle decision depends on state and exit evidence.*

The lab retains the source's Python REPL, filesystem inspection and Nginx stop/start exercise. Inspect standard output, the working directory and the running process before changing application configuration. A shell inside a running container is an additional process, not the original server becoming a shell.

## Trace the host request to the server

The server listens on port 8000 inside its container. The laptop reaches a separately published host port, normally 18801 in this isolated lab. Figure 2 shows why publishing a port and choosing a listening interface are different operations.

```mermaid
flowchart LR
    H["Host client"] -->|Published host port| P["Container interface"]
    P -->|Internal port 8000| S["Python HTTP server"]
```

*Figure 2: The host route needs both a published port and a reachable container interface.*

Binding the server to all container interfaces allows the forwarded connection to arrive. Container-local loopback accepts only connections in that network namespace. Publishing on host loopback restricts the host-facing route to the laptop. It does not change the server's internal interface.

If the host port is already allocated, inspect the owner and choose another host port. Do not stop an unrelated process merely to reproduce an example. The source's independent challenge uses port 9000, and the helper allows a different challenge port when that port is occupied. Internal port 8000 can remain unchanged.

## Mount the code and facts for development

A base Python image does not contain the repository's source. A **bind mount** exposes a host directory at a container path. Running the app as a Python module from its project directory makes the package layout explicit instead of relying on a changed import path.

Figure 3 shows the live file relationship. Both code and facts are mounted read-only in this first checkpoint. The server rereads facts for each question, so a host edit can affect the next response without a new image.

```mermaid
flowchart LR
    F["Host lab directory"] -->|Read-only bind| W["Container workspace"]
    W -->|Import module| A["Assistant process"]
    W -->|Read facts| A
```

*Figure 3: The host owns these files; the base image alone cannot supply them.*

A missing source file suggests a mount or working-directory problem. An unavailable knowledge document is a distinct server-side failure. A read-only mount prevents container writes. It does not stop the owner editing the host file. Later sessions compare this with code copied into an image and database data stored in a named volume.

## Trace one question through validation and matching

The minimal HTTP server accepts a health request and an ask request. It bounds the request body to 4096 bytes, decodes UTF-8 JSON and requires an object with a nonempty string question. A decoded array or null is valid JSON but not a valid request object. Explicit shape validation corrects a gap in the original source before dictionary access.

After validation, the assistant reads one fact per nonempty line, lowercases word tokens for matching and removes a small set of question stop words. It selects the first fact with the greatest positive overlap. A tie keeps the earlier fact. No overlap returns No matching information found. This is deterministic word matching, not semantic retrieval or a factuality guarantee.

For the source question What is Docker Compose?, the Compose fact wins through the distinctive Compose token. A question about Redis finds the caching/queues fact. A new unique token in a host fact demonstrates mount visibility without relying on semantic interpretation.

| Input or failure | Expected behavior | Why |
| --- | --- | --- |
| Valid question object | Answer and echoed question | Required contract is satisfied |
| Array, null or blank question | Client error | JSON syntax alone is insufficient |
| Invalid UTF-8/JSON or oversized body | Client error | Reject before matching |
| Missing document | Server error | A failed read is not an empty document |
| Unknown route | Not found | Route selection precedes answer logic |

*Table 2: Request errors and missing application data cross different boundaries.*

The initial server is for local learning. It has no authentication, TLS termination, hostile-client hardening or production concurrency policy. Improving request validation does not turn it into an internet-facing service.

## Diagnose before restarting

Collect running/all-container state, logs, published ports, the process interface, mounts and working directory. A normal exit needs a long-running command only if a service was intended. A name conflict needs a lifecycle decision. A missing source path needs the correct mount. A server bound only to container loopback needs a different interface. Repeatedly restarting the same configuration cannot repair those mismatches.

The lab ends with a host-port change, an observed mounted edit and stop/start without deleting source. Its tests deliberately fail on the untouched JSON starter. Complete the Python contract, then use the real-container checks and [interview prompts](../interview/questions.md) to explain the evidence.

## Check your reasoning

<details><summary>Why does a successful one-off Python container stop?</summary><p>The main process exits after completing the command. Inspect its exit status and logs. A stopped instance is distinct from a removed instance and from the reusable image.</p></details>
<details><summary>Why can publishing a port still leave the server unreachable?</summary><p>The server may listen only on container-local loopback, or the host publication may target the wrong internal port. Inspect the process interface and both sides of the mapping.</p></details>
<details><summary>Why reject null before reading a question field?</summary><p>Null is valid JSON syntax but does not satisfy the object contract. Checking the shape prevents an accidental attribute error and supplies a deliberate client-error response.</p></details>

## References

Adapted from Day 1 of the [local source](../../../../../crash_courses/Docker_AI_Engineer_Days_1-4.md), DS-004 through DS-012. Explicit top-level JSON validation, ownership-labelled helpers and alternate host ports are additions. See the [learner lab and notebook](../lab/README.md) for commands and tests.

Primary references checked 8 December 2026: [Docker running containers](https://docs.docker.com/engine/containers/run/), [bind mounts](https://docs.docker.com/engine/storage/bind-mounts/) and [Python HTTP server limits](https://docs.python.org/3.12/library/http.server.html).
