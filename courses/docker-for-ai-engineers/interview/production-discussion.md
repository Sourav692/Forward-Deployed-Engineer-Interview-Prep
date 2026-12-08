# Docker: what changes in production?

Use the final session's theory and interview allocation for this discussion. The same questions can be revisited during the final ten minutes of the mock. The controls below are proposals to defend, not deployments completed by the course.

The local stack runs on one Docker engine. For delivery, propose an image registry, a pinned image digest, a build provenance check, and a rollback to a tested image. Explain how configuration and secrets arrive separately. Recreating an API with a new image is a different operation from restarting its existing container.

For security, keep database and cache ports internal, retain the non-root user and read-only data mount, and identify where authentication, authorisation, TLS, and secret rotation would enter. The standard-library/teaching API has no claim to internet-facing hardening.

For monitoring, distinguish process liveness, dependency readiness, failed requests, active database connections, resource pressure, and shutdown outcomes. Name an alert and the operational action it should trigger. Startup health ordering does not provide continuing failover.

For scale and recovery, explain why a fixed host port blocks two published replicas. Propose internal replicas and a proxy with readiness routing, then consider connection pooling, migrations, and measured resource limits. A retained volume proves container-replacement persistence. Recovery from host loss needs independent backups and a restore test.

## Defend two decisions

1. An image has been rebuilt but requests report old code. Which deployment evidence would you inspect?

2. Redis is unavailable while HTTP liveness succeeds. What should routing and the operator observe?

3. The host is lost. What recovery evidence is missing from the volume-recreation demonstration?

Use one observation from your own run for each answer. Name the proposed change, an alternative, its cost or failure mode, and a verification step. Keep a diagram and [decision record](decision-record-template.md). The reviewer uses [the separate key](mock/reviewer-key.md).

The course [reference list](../references/README.md) records tested runtime limits. Primary references checked for this assessment on 8 December 2026: [Compose startup ordering](https://docs.docker.com/compose/how-tos/startup-order/) and [Docker volumes](https://docs.docker.com/engine/storage/volumes/). Source documentation describes platform behaviour. It does not establish that proposed production controls have been implemented here.
