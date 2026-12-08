# Sources and runtime limits

The canonical teaching source is [Docker for AI Engineers Days 1–4](../../../crash_courses/Docker_AI_Engineer_Days_1-4.md). Original Markdown/HTML/DOCX remain unchanged. The [source topology](source-architecture.txt) is retained as text, alongside its explanatory redraw in D04. Source concepts are mapped in each theory manifest; detailed audits stay in the private task area.

Authored additions include notebooks, explicit starter/reference selection, JSON-object validation, locked environment groups, labelled resource helpers, non-root/permission checks, isolated cache experiments, graceful shutdown and memory-limit diagnosis, capstone and interview prompts. The source's unsupported Day 5 worker promise is labelled optional future work rather than an implemented dependency.

Primary documentation checked 8 December 2026:

- [Docker run/lifecycle](https://docs.docker.com/engine/containers/run/), [Dockerfile](https://docs.docker.com/reference/dockerfile/), [cache invalidation](https://docs.docker.com/build/cache/invalidation/), [bind mounts](https://docs.docker.com/engine/storage/bind-mounts/).
- [Compose startup/shutdown](https://docs.docker.com/compose/how-tos/startup-order/), [services](https://docs.docker.com/reference/compose-file/services/), [volumes](https://docs.docker.com/reference/compose-file/volumes/), [interpolation](https://docs.docker.com/compose/how-tos/environment-variables/variable-interpolation/), [resource constraints](https://docs.docker.com/engine/containers/resource_constraints/).
- [uv in Docker](https://docs.astral.sh/uv/guides/integration/docker/), [FastAPI containers](https://fastapi.tiangolo.com/deployment/docker/), [Uvicorn settings](https://uvicorn.dev/settings/), [Python HTTP server limitations](https://docs.python.org/3.12/library/http.server.html).

Runtime family: Python 3.12; Docker Engine 29.9.2/Desktop 4.96.3 on arm64 in the author's environment; PostgreSQL17 and Redis7 images; uv bootstrap 0.12.13; Python dependency versions in the root uv.lock. Mutable base/image tags remain external inputs; no claim of digest-level image reproducibility is made. The committed lock does not certify an external registry or replace upgrade/security review.

Only macOS with Linux containers has execution evidence. Human timings and independent learner performance are unvalidated. The cumulative mock and rubric are authored. Learner readiness calibration, final audit and packaging remain. Local API health/readiness, successful shutdown and OOM probes are narrow observations, not production availability guarantees.
