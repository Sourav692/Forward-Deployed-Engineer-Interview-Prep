---
title: "Retry a request within a clear budget"
subtitle: "Recover from selected failures without duplicating writes or extending waits indefinitely."
track: Engineering crash courses
module_group: Resilient API Integrations
module_code: R03
module_name: Safe retries and jitter
lesson: 1
lessons: ["Retry a request within a clear budget"]
level: intermediate
reading_time: "10 min"
source: "Resilient Integrations source, Day 3; expanded course checkpoint"
author: Sourav Banerjee
last_updated: "8 December 2026"
tags: [HTTP, retries, deadlines, idempotency]
---

## A second request can make the failure worse

A ticket lookup receives two unavailable responses before the service recovers. Repeating that read can help. A ticket-creation request is different: if the service created the ticket and the response was lost, another request may create a second ticket.

A **retry policy** decides whether another attempt is eligible, when it may start, and when the caller receives a final failure. It needs both a failure classification and an operation contract. A timeout establishes that a response was not obtained in time. It does not establish that a write had no effect.

> **What you'll learn**
>
> - Apply one bounded retry policy to selected failures and replay-safe operations.
> - Calculate capped exponential backoff with full jitter.
> - Trace attempt limits, remaining time, and stable caller outcomes.

The course supplies the earlier client contract and uses a fictional local ticket service. A deterministic sender makes timing decisions inspectable without real waiting. A separate local HTTP check demonstrates the same recovery through an actual client and server.

## Decide eligibility before waiting

A **replay-safe operation** can be repeated under a known service contract without introducing an unintended extra effect. HTTP defines idempotent methods, but a wrapper still needs to respect the actual endpoint's behavior. This checkpoint automatically permits read methods and requires an explicit replay contract for other methods. PUT and DELETE are idempotent by definition, but this checkpoint requires an explicit contract for them too. A client-side idempotency header alone cannot establish that contract.

The source lists selected transient statuses and transport failures, not every exception. This checkpoint's policy permits 408, 429, 502, 503, and 504, plus configured connect/read timeout exceptions. Ordinary request or permission failures stop. Other transport failures stop unless a later service-specific policy establishes that they are transient.

The reference's permanent-failure category means this configured wrapper will not retry. It does not prove that every excluded status, such as an HTTP 500, is permanently unrecoverable in every service.

Figure 1 shows the decision boundary after each attempt. An eligible status still cannot authorize an unsafe write replay.

```mermaid
flowchart LR
    A["Attempt request"] --> B["Check result and budgets"]
    B -->|Success in time| S["Return response"]
    B -->|Stop| F["Typed final failure"]
    B -->|Safe retry fits| J["Jitter then retry"]
    J --> A
```

*Figure 1: Eligibility and both budgets control the retry loop.*

For a non-replay-safe write, the first attempt is allowed. A subsequent transient signal returns an explicit unsafe-replay failure instead of creating another effect. The caller can reconcile with the service or present an uncertain result. Successful first writes remain successful.

A retry-eligible response with a Retry-After header requires a service-hint policy. For example, a 429 or 503 can carry that hint. This R03 checkpoint returns a typed deferred-retry outcome rather than ignoring it. R04 adds parsing and deadline-aware honoring of the hint. A 429 without a hint follows the bounded jitter policy here.

R04 supplies an optional hint adapter to this same owner. When enabled, it parses the hint and returns a delay subject to the existing safety, attempt and remaining-budget checks. It does not wrap the policy in another loop. Default R03 behavior still stops at the explicit handoff. With an adapter, the last attempt stops before calculating another wait, and invalid adapter output stops explicitly.

## Spread retries with full jitter

**Exponential backoff** increases a waiting ceiling after failures. With attempt numbers starting at one, the ceiling is the smaller of cap and base multiplied by two to the power of attempt minus one. **Full jitter** samples uniformly from zero to that ceiling.

The source's illustrative base is 0.25 seconds and its cap is four seconds. A deterministic test selects the midpoint to expose the calculation. Table 1 traces two failures followed by recovery, with no simulated request duration.

| Attempt | Response | Waiting ceiling | Chosen midpoint wait | Next decision |
|---|---|---|---|---|
| 1 | 503 | 0.25 seconds | 0.125 seconds | Another attempt fits |
| 2 | 503 | 0.5 seconds | 0.25 seconds | Another attempt fits |
| 3 | 200 | No further wait | Zero | Return success |

*Table 1: The scripted recovery uses three calls and 0.375 seconds of simulated waiting.*

The midpoint is a test choice. A real random sample can be anywhere in the interval. Test the interval and cap at their boundaries instead of requiring one random schedule. Jitter spreads synchronized callers, while attempt and time budgets bound the amount of work each caller schedules. Jitter alone does not limit fleet-wide request volume.

## Keep attempt limits and elapsed budgets separate

An **attempt limit** bounds the number of calls. A **time budget** bounds how long the operation may keep scheduling work. Count request duration and waiting against the same monotonic clock. A remaining budget can be exhausted before the attempt limit is reached.

Before an attempt, pass the sender no more than the smaller of its per-attempt timeout and the remaining budget. After a failure, check eligibility and attempt exhaustion before computing another wait. Do not sleep after the final attempt. If a proposed delay consumes all remaining time, return a budget failure without sleeping or issuing another call.

The synchronous sender is a boundary of this implementation. It must honor its timeout contract. The wrapper checks elapsed time after the sender returns and rejects a late success, but it cannot forcibly cancel an uncooperative in-flight operation. HTTP client's phase timeouts are not automatically a strict end-to-end deadline. A late write may still require reconciliation.

Table 2 shows two time failures that an attempt counter alone cannot detect.

| Case | State | Correct result |
|---|---|---|
| Budget is 0.1 seconds, proposed wait is 0.125 seconds | Another wait cannot leave time to call | Budget failure after the first attempt |
| Sender returns success after a one-second budget has elapsed | Response is late | Budget failure with no second attempt |

*Table 2: Scheduling limits and observed elapsed time both affect the final outcome.*

## Give retries one owner

The transport wrapper owns the loop in this checkpoint. Business logic receives a response or a stable typed error. It should not start another independent retry loop around the same operation without accounting for the combined budget.

Figure 2 illustrates the **retry-multiplication failure**. If a caller starts three operation attempts and each inner wrapper can issue three service calls, the combined construction can issue nine calls. This arithmetic is an illustrative failure design, not a behavior encouraged by the supplied wrapper.

```mermaid
flowchart LR
    C["Caller retry loop"] -->|Up to three starts| W["Wrapper retry loop"]
    W -->|Up to three each| S["Ticket service"]
```

*Figure 2: Independent retry owners can multiply load instead of sharing one operation budget.*

The caller should decide its business action from the final failure category: correct a permanent request, reconcile an uncertain write, reduce demand for a rate-limit outcome, or surface exhausted availability. The wrapper's attempt events identify status or timeout category, chosen delay, and final outcome. They do not need request bodies or credentials to explain this local trace.

## Diagnose the policy from evidence

Table 3 connects planted defects to checks. A loop that eventually succeeds can still be wrong if it exceeds the caller's budget or replays a write blindly.

| Defect | Evidence | Repair |
|---|---|---|
| Every status is retried | Several calls after a 401 | Classify permanent failures before waiting |
| A POST is repeated after a timeout | Two calls without a service replay contract | Return uncertain-write failure |
| Delay keeps growing | Ceiling exceeds the cap | Apply the cap before sampling |
| Last failure still sleeps | A wait follows attempt exhaustion | Stop before calculating another delay |
| Nested loops own retries | Service calls exceed the intended attempt limit | Centralize ownership and budget |
| Header is ignored | 429 or 503 is replayed despite a Retry-After hint | Honor the hint through policy or stop explicitly |

*Table 3: Request counts, elapsed time, and outcomes are stronger evidence than a successful final response alone.*

## Check your reasoning

<details><summary>Why is a transient status insufficient to authorize replay?</summary><p>The operation may have side effects. Its service contract must establish that repetition is safe. A lost response can leave a write's result unknown even when retrying a read would be appropriate.</p></details>

<details><summary>How should a full-jitter test handle randomness?</summary><p>Inject the random sampler and verify the zero and ceiling boundaries, the attempt-dependent ceiling, and its cap. Use a deterministic midpoint for a worked trace, without treating that midpoint as the production schedule.</p></details>

<details><summary>Does passing the remaining time as a timeout prove a strict deadline?</summary><p>No. The sender and its transport must enforce the relevant timeout behavior. This synchronous wrapper bounds further scheduling and rejects late results, but cannot cancel an uncooperative call or undo a completed write.</p></details>

## References

Expanded from Day 3 of the [local integrations source](../../../../../crash_courses/resilient_integrations_crash_course.html). Injected time/randomness, explicit stable errors, the late-result guard, and local HTTP simulator are additions.

Primary references checked 8 December 2026: [HTTP idempotent-method semantics](https://www.rfc-editor.org/rfc/rfc9110.html#section-9.2.2) and [HTTPX timeout distinctions](https://www.python-httpx.org/advanced/timeouts/).
