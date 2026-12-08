# Resilient API Integrations: what changes in production?

Use the final session's theory and interview allocation for this discussion. The same questions can be revisited during the final ten minutes of the mock. The controls below are proposals to defend, not deployments completed by the course.

The synchronous client bounds scheduling and rejects late results. A production caller may need cancellable execution to enforce a stricter deadline. Cancellation still cannot establish that a remote write had no effect. Specify a receipt or business-identifier reconciliation contract before repeating an uncertain operation.

Credential renewal needs a documented expired-credential signal. Permission denial needs scope or account repair. Propose credential storage, rotation, and minimal access without putting credentials in logs. The local simulator has no renewal service and its in-memory idempotency store does not survive restart.

Monitor actual requests, retries, operation outcomes, remaining budget, and quota responses separately. Use route templates and safe correlation IDs. Explain how an alert distinguishes credential breakage from service unavailability.

For scale, identify the provider's quota scope before proposing a shared limiter or queue. A sleeping worker cannot coordinate other workers. Durable checkpoints need a stated snapshot/cursor contract and concurrency ownership. Moving the local file to shared storage does not provide leases, conflict resolution, or transactional publication by itself.

## Defend two decisions

1. A worker restarts after an uncertain POST. What evidence permits another submission?

2. Ten workers share one account quota. What admission and recovery policy would you propose?

3. Requests finish but decoding overruns the caller budget. Which guarantee did the synchronous wrapper demonstrate?

Use one observation from your own run for each answer. Name the proposed change, an alternative, its cost or failure mode, and a verification step. Keep a diagram and [decision record](decision-record-template.md). The reviewer uses [the separate key](mock/reviewer-key.md).

The course [reference list](../REFERENCES.md) records tested runtime limits. Primary references checked for this assessment on 8 December 2026: [HTTPX timeouts](https://www.python-httpx.org/advanced/timeouts/) and [HTTP semantics](https://www.rfc-editor.org/rfc/rfc9110.html). Source documentation describes platform behaviour. It does not establish that proposed production controls have been implemented here.
