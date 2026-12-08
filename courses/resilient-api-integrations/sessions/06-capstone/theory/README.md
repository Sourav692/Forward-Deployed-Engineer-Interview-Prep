---
title: "Assemble and defend a resilient ticket client"
subtitle: "Connect the reviewed policies, then test a changed contract and unfamiliar failure sequences."
track: Engineering crash courses
module_group: Resilient API Integrations
module_code: R06
module_name: Assemble and defend a resilient ticket client
lesson: 1
lessons: ["Assemble and defend a resilient ticket client"]
level: intermediate
reading_time: "10 min"
source: "Resilient Integrations source; expanded course checkpoint"
author: Sourav Banerjee
last_updated: "8 December 2026"
tags: [HTTP, Python, reliability]
---

## A client that passes one recovery trace can still be unsafe

A wrapper recovers from 503 and returns a ticket. It can still duplicate a creation request, repeat a forbidden call, accept malformed data or restart every page with a fresh time budget. The independent capstone checks those interactions together rather than treating one successful retry as completion.

The goal is a small ticket client with read, create and paginated collection operations. It returns canonical ticket objects or stable errors. The earlier reviewed policies are supplied explicitly as checkpoints. The candidate owns the final orchestration and response adapter instead of importing a completed capstone solution.

> **What you'll learn**
>
> - Compose one retry owner with shared budgets, validation and stable caller failures.
> - Verify safe writes, auth failures, resume state and redacted evidence together.
> - Review unfamiliar code and adapt a response contract without silently breaking callers.

## Follow one operation through its owners

Figure 1 shows the composition. The page collector calls the same request operation for each page with only its remaining budget. It does not own another transient retry loop.

```mermaid
flowchart LR
    C["Business operation"] --> O["Client orchestration"]
    O --> R["One retry owner"]
    R --> S["Raw send to ticket service"]
    R --> V["Validate, then return or final error"]
```

*Figure 1: Retry scheduling, transport and response validation have explicit owners.*

Before calls, validate configuration, request identity, destination and write safety. Each attempt receives clamped phase timeouts. After a received success, decode JSON and required fields, then check elapsed time again. A late valid result still fails the declared caller budget.

For a supported write, retain the same key and payload across every attempt. For an unsupported uncertain write, stop after the first call. A body or schema problem is final under this contract. The wrapper emits one attempt event per actual call and one final event per request operation, including a failed operation.

## Evaluate observable behavior rather than internal shape

Table 1 states the acceptance boundaries. Tests observe calls, effects, waits, caller results and persisted state. They do not require one particular arrangement of helper functions.

| Scenario | Observable requirement |
| --- | --- |
| 503, 503, 200 read | Three calls, bounded jitter, successful result |
| 401, 403 or invalid schema | One call and the appropriate stable error |
| Hint exceeds remaining time | No sleep or additional request |
| Supported write loses its response | Same operation replayed, one effect |
| Unsupported write loses its response | One call and unsafe-write outcome |
| Page fetch fails after progress | Prior committed page survives and resumes |
| Response arrives too late | Budget error even if status is 200 |
| Diagnostic sentinel in input | No token, key, body or title in emitted events |

*Table 1: Recovery must preserve time, state and caller semantics together.*

Deterministic transport tests inject elapsed time and selected HTTPX faults. Real loopback tests separately exercise a physical read timeout and a post-commit delayed response. A mock is useful for repeatable policy evidence, but it cannot certify actual socket timeout behavior. The real teaching server is not a load, TLS, pooling or distributed-concurrency benchmark.

## Adapt the changed response contract

The original service returns id, title and status. The changed fixture returns ticket_id, title and status. The capstone uses an explicit version-two adapter that maps ticket_id back to the canonical id. It rejects an ambiguous object if both identifiers disagree.

The canonical caller result remains stable. A missing new identifier or unsupported schema version fails instead of guessing from unrelated fields. Page items pass through the same adapter before publication, which prevents a read endpoint fix from leaving pagination incompatible.

Changing page size from two to one is a second compatibility probe. It works only because this simulator's cursor refers to a position within an immutable snapshot independently of the page size. Existing complete state remains a saved snapshot. Returning it is a local read: it does not re-check the caller's current permission or the source's current state. The checkpoint scope comes from the configured `principal`, which is caller-supplied configuration rather than an authorization check. A fresh collection requires a deliberately new state path.

## Review unfamiliar retry code

A review exercise supplies a wrapper with an inner retry owner and an outer business loop. Its failure fixture lets the candidate count the combined service calls and trace the lost deadline. The task is to reproduce the defect, assign retry ownership and retain the caller contract while repairing it.

A useful review names the trigger, observed effect, violated requirement and a regression check. Saying that a loop looks inefficient is weaker than demonstrating that two outer starts each trigger three inner calls under what was meant to be a three-call policy. The separate reviewer key contains the worked repair and remains outside the candidate module.

## Defend the remaining production decisions

This client is synchronous and cannot forcibly cancel all in-flight work. Its idempotency state disappears with the simulator process. Its resume file assumes one writer and a stable source snapshot. Its quota hints coordinate only the current caller. These limits remain after passing the acceptance suite.

A candidate can propose durable idempotency storage, explicit cancellation, shared admission control, transactional collection state or provider-specific token renewal. Each proposal needs a failure model and a test plan. The optional circuit-breaker extension should come after the retry behavior works: define open, half-open and closed transitions, how probes consume budget, and which final failures count toward opening. No breaker is implemented in the core capstone.

The authored session timeboxes are estimates. Agent execution demonstrates that the materials run, not that a learner completed an independent interview attempt. Record actual study and unaided assessment evidence separately when available. Use the [cumulative mock](../../../interview/mock-interview.md) and [rubric](../../../interview/rubric.md) for a separate observed assessment with provisional thresholds.

The [production discussion](../../../interview/production-discussion.md) asks how an uncertain write is reconciled before any repeat, where a shared limiter belongs once the provider's quota scope is known, and why moving the checkpoint file to shared storage does not give it leases. The [remediation map](../../../interview/remediation.md) points each weak objective to a further lab or card exercise.

## Check your reasoning

<details><summary>How does a page collection preserve one elapsed budget?</summary><p>It records one outer deadline. Each page operation receives only the time still remaining, including earlier calls and waits. The request policy remains the sole retry owner.</p></details>
<details><summary>Why adapt page items as well as a single-ticket response?</summary><p>Both operations return the same caller ticket type. Updating only the single-ticket route leaves collection unable to validate or publish version-two records consistently.</p></details>
<details><summary>What evidence supports claiming safe write recovery?</summary><p>Show the documented server key contract, unchanged key and payload, two observed calls after the lost response and one server effect. Client success alone cannot prove the effect count.</p></details>

## References

The SDK, read/create operations and five source acceptance requirements expand Day 6 of the [local integrations source](../../../../../crash_courses/resilient_integrations_crash_course.html). Pagination, changed schema, unfamiliar-code review and independent evidence requirements are authored additions. See the [capstone lab](../lab/README.md) and its separate reference only after attempting the candidate task.

Primary references checked 8 December 2026: [HTTPX transport testing](https://www.python-httpx.org/advanced/transports/) and [HTTP retry semantics](https://www.rfc-editor.org/rfc/rfc9110.html#section-9.2.2).
