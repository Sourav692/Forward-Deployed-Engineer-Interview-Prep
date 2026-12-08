# Resilient API Integrations with Python

Build a synchronous ticket-service client that recovers from selected failures, respects caller time, preserves write safety and explains final outcomes. All six sessions are authored. Personal timing remains deferred. These are repository files without site routes.

Use the [shared setup](../crash-course-kit/README.md) for the root Python environment, notebook execution, and explicit starter/solution selection. Authors follow the [file contract](../crash-course-kit/AUTHORING.md). The curriculum map is `course.json`.

| Session | Topic | Status |
|---|---|---|
| R01 | [Contracts and failure semantics](sessions/01-contracts/README.md) | Authored |
| R02 | [Reusable client and deadlines](sessions/02-client-deadlines/README.md) | Authored |
| R03 | [Safe retries and full jitter](sessions/03-retries/README.md) | Authored |
| R04 | [Service hints and resumable pages](sessions/04-rate-limits-pagination/README.md) | Authored |
| R05 | [Supported writes and diagnostics](sessions/05-writes-diagnostics/README.md) | Authored |
| R06 | [Independent client capstone](sessions/06-capstone/README.md) | Authored |

Each session includes complete Markdown and offline HTML theory, a learner/reference notebook pair, Python starter/reference files, fictional fixtures, behavior tests, hints and four reserved interview cards. Follow R01 through R06 in order. Later labs explicitly supply reviewed prerequisites so each selected task can be attempted without reconstructing earlier work. They never substitute a missing candidate with a solution.

Start with [setup commands](SETUP.md). Allow 90 minutes per session provisionally, including theory, implementation/debugging and spoken practice. Read Python, JSON and the basic HTTP statuses before R01. The [measurement instructions](MEASUREMENTS.md) let you add actual numbers later without blocking authoring.

Use the [independent capstone](capstone/README.md), [24-question bank](interview/questions.md) and separate [answer index](interview/answer-key.md) after the guided work. The [unfamiliar-code review](interview/code-review/README.md) adds a reproducible defect and regression task. The [cumulative mock](interview/mock-interview.md), [rubric](interview/rubric.md) and [remediation map](interview/remediation.md) provide the separate interview assessment. Learner calibration and release packaging remain.

The local service needs no external account or API key. Read [source and guarantee limits](REFERENCES.md) before claiming strict cancellation, durable idempotency or cross-worker quota control. The original source files remain unchanged.
