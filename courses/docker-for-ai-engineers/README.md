# Docker for AI Engineers

Four sessions and an independent capstone are authored in this repository. They combine theory, executable notebooks, Python/configuration work, failure diagnosis and 24 session interview cards. Human completion times and readiness remain unvalidated. The cumulative mock, rubric and remediation are authored. Final audit, learner calibration and packaging remain. The course is not part of the site.

Start with [setup](SETUP.md). Follow the sessions in order, or use each supplied checkpoint independently. The assistant evolves from a standard-library HTTP server to FastAPI, PostgreSQL/Redis and Compose. Retrieval remains deterministic keyword matching with fictional facts. No external AI key is needed.

| Session | Learning material | Provisional active allowance |
| --- | --- | --- |
| D01 | [Containers, processes, ports and bind mounts](sessions/01-containers/README.md) | 150 min |
| D02 | [Application images, build context/cache and non-root execution](sessions/02-images/README.md) | 150 min |
| D03 | [Networking, persistence, cache and permissions](sessions/03-networking-storage/README.md) | 180 min |
| D04 | [Compose, readiness, shutdown and resource diagnosis](sessions/04-compose-operations/README.md) | 150 min |

These are budgets, not observed timings. The additional final mock budget is 60 minutes, making the provisional Docker total 11.5 hours. Use the [measurement instructions](MEASUREMENTS.md) to add your actual results later without blocking authoring.

Each session has complete Markdown/offline HTML theory, a notebook pair importing Python modules, explicit starter/reference code, fixtures, tests, hints and separate interview keys. Start with the learner variant, preserve failures and record assistance. A notebook that inspects an incomplete starter is not an independent implementation pass.

Finish the [capstone](capstone/README.md), use the [command reference](COMMANDS.md), and revisit [interview practice](interview/questions.md) using a changed example. [References and runtime limits](references/README.md) record source provenance and checked mechanisms. The [authoring contract](../crash-course-kit/AUTHORING.md) applies to maintained content. Stable IDs live in `course.json`.

Use the [cumulative mock](interview/mock-interview.md), [rubric](interview/rubric.md), [blank scorecard](interview/scorecard-template.md), and [remediation map](interview/remediation.md) after the capstone. The proposed gate requires observed independent evidence and remains uncalibrated. Human timings and scores stay blank until observed.
