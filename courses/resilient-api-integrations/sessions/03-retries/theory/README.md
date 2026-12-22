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
reading_time: "12 min"
source: "Resilient Integrations source, Day 3; expanded course checkpoint"
author: Sourav Banerjee
last_updated: "22 December 2026"
tags: [HTTP, retries, deadlines, idempotency]
---

## A second request can make the failure worse

Picture two requests to the same ticket service. The first one looks up a ticket. It gets two "service unavailable" replies, and then the service recovers. Sending that read again helps, because looking up a ticket changes nothing.

The second request creates a ticket. Say the service saves the ticket, but the reply gets lost on the way back. If your code sends the request again, the service may create a second ticket.

A **retry policy** is the set of rules that decides three things after a failure. It decides whether another attempt is allowed, when that attempt may start and when the caller gets a final failure. To make those calls, it needs two inputs. One is a classification of the failure, the kind you built in R01. The other is the operation's contract, which tells you whether repeating it is safe.

Keep one fact in mind for the whole lesson. A timeout tells you that a reply didn't arrive in time. It doesn't tell you that a write had no effect.

> **What you'll learn**
>
> - Apply one retry policy, with fixed limits, to selected failures and to operations that are safe to repeat.
> - Calculate exponential backoff with a cap and full jitter.
> - Trace attempt limits, remaining time and the stable outcome the caller sees.

The course hands you the client contract from the earlier sessions and uses a made-up local ticket service. A **deterministic sender** is a fake sender that returns scripted replies on a fake clock. It lets you inspect every timing decision without any real waiting. A separate local HTTP check shows the same recovery with a real client and server.

## Decide eligibility before waiting

Before the wrapper waits or tries again, it checks whether a retry is allowed at all. Two checks decide that. The operation must be safe to repeat, and the failure must be one the policy selects.

Start with the operation. A **replay-safe operation** is one you can repeat, under a known service contract, without causing an extra effect you didn't intend. Looking up a ticket is replay-safe. Creating a ticket isn't, unless the service's contract says it handles repeats. HTTP defines some methods as idempotent, meaning that sending one twice has the same intended effect as sending it once. Even so, your wrapper still has to respect what the real endpoint does.

This checkpoint allows read methods automatically. Every other method needs an explicit replay contract. PUT and DELETE are idempotent by definition, but this checkpoint still asks for a contract before it replays them. An idempotency header added on the client side can't set up that contract by itself.

Now the failure. The source lists a few selected temporary statuses and transport failures. It doesn't cover every exception. This checkpoint's policy allows retries for 408, 429, 502, 503 and 504, plus the connect and read timeout exceptions it's configured for. Ordinary request failures and permission failures stop right away. Other transport failures stop too, unless a later policy written for that specific service shows they're temporary.

The reference calls some failures permanent. That only means this wrapper, as configured, won't retry them. It doesn't prove that every status left out, such as an HTTP 500, can never recover in any service.

Figure 1 shows the decision the wrapper makes after each attempt. A status that qualifies for a retry still can't approve replaying a write that isn't safe.

```mermaid
flowchart LR
    A["Attempt request"] --> B["Check result and budgets"]
    B -->|Success in time| S["Return response"]
    B -->|Stop| F["Typed final failure"]
    B -->|Safe retry fits| J["Jitter then retry"]
    J --> A
```

*Figure 1: Eligibility and both budgets control the retry loop.*

Take a write that isn't replay-safe, like creating a ticket. The first attempt is always allowed. If a temporary failure comes back after it, the wrapper returns an explicit unsafe-replay failure instead of creating another effect. The caller can then reconcile with the service, which means checking what really happened there, or show an uncertain result. A first write that succeeds stays a success.

Some replies carry a **Retry-After** header. It's the service's hint about how long to wait before trying again. A 429 or a 503 can carry one. Handling that hint needs its own service-hint policy. When a retry-eligible reply carries the hint, this R03 checkpoint returns a typed deferred-retry outcome. That's a clear result telling the caller the service asked for a later retry, and the hint isn't silently dropped. R04 adds parsing of the hint and honors it within the deadline. A 429 with no hint follows this lesson's bounded jitter policy.

R04 also supplies an optional hint adapter that plugs into this same retry owner. When you turn it on, it parses the hint and returns a delay. That delay still has to pass the existing checks for safety, attempts and remaining time. The adapter doesn't wrap the policy in a second loop. By default, R03 still stops at the explicit handoff. With the adapter on, the last attempt stops before working out another wait. If the adapter returns something invalid, the wrapper stops with an explicit failure.

## Spread retries with full jitter

When many callers fail together and then retry after the same pause, they arrive at the service together again. Jitter spreads them out by adding randomness to each wait.

**Exponential backoff** raises a waiting ceiling after each failure. Number the attempts from one. The ceiling is the smaller of two values, the cap or the base multiplied by two to the power of (attempt minus one). **Full jitter** then picks the actual wait at random, with every value from zero up to that ceiling equally likely.

The source's example base is 0.25 seconds and its cap is four seconds. With that base, attempt 1 gets a ceiling of 0.25 seconds, attempt 2 gets 0.5 seconds and attempt 3 gets 1 second. The ceiling keeps doubling until it reaches the four-second cap.

A deterministic test picks the midpoint of each range, which makes the calculation visible. Table 1 traces two failures followed by recovery. It doesn't simulate any time spent on the requests themselves.

| Attempt | Response | Waiting ceiling | Chosen midpoint wait | Next decision |
|---|---|---|---|---|
| 1 | 503 | 0.25 seconds | 0.125 seconds | There's room for another attempt |
| 2 | 503 | 0.5 seconds | 0.25 seconds | There's room for another attempt |
| 3 | 200 | No more waiting | Zero | Return the success |

*Table 1: The scripted recovery uses three calls and 0.375 seconds of simulated waiting.*

The midpoint is only a test choice. A real random pick can land anywhere in the range. Test the range and the cap at their edges instead of expecting one fixed random schedule.

Jitter spreads out callers that would otherwise retry in step. The attempt and time budgets limit how much work each caller schedules. Jitter by itself doesn't limit the total number of requests across the whole fleet.

## Keep attempt limits and elapsed budgets separate

An **attempt limit** caps how many calls you make, such as three. A **time budget** caps how long the operation may keep scheduling work, such as one second. Measure request time and waiting time on the same monotonic clock, a clock that only moves forward. The time budget can run out before you reach the attempt limit.

The order of checks matters. Before each attempt, give the sender a timeout no longer than the smaller of two values, its per-attempt timeout or the time left in the budget. After a failure, check eligibility and whether the attempts are used up. Only then compute another wait. Never sleep after the final attempt. If the proposed wait would use up all the time that's left, return a budget failure right away, without sleeping or making another call.

The sender here is synchronous, meaning the wrapper waits for it to return before it does anything else. That's a boundary of this implementation. The sender must honor its own timeout. The wrapper checks the elapsed time after the sender returns and rejects a success that arrives late. It can't force-cancel a call that's still running and ignoring its timeout.

An HTTP client's phase timeouts, the separate limits for steps like connecting and reading, don't automatically add up to a strict end-to-end deadline. A write that finishes late may still need reconciliation.

Table 2 shows two time failures that counting attempts alone would miss.

| Case | State | Correct result |
|---|---|---|
| The budget is 0.1 seconds and the proposed wait is 0.125 seconds | After that wait, no time would be left for a call | Budget failure after the first attempt |
| The sender returns success after a one-second budget has run out | The reply came too late | Budget failure, with no second attempt |

*Table 2: Scheduling limits and observed elapsed time both affect the final outcome.*

## Give retries one owner

In this checkpoint, the transport wrapper owns the retry loop. Business logic gets back either a response or a stable typed error. It shouldn't start its own retry loop around the same operation unless it accounts for the combined budget.

Figure 2 shows what goes wrong otherwise, the **retry-multiplication failure**. Say a caller starts the operation up to three times, and each time the inner wrapper can make up to three service calls. Together they can send nine calls to the service. This arithmetic shows a bad design on purpose. The supplied wrapper doesn't encourage it.

```mermaid
flowchart LR
    C["Caller retry loop"] -->|Up to three starts| W["Wrapper retry loop"]
    W -->|Up to three each| S["Ticket service"]
```

*Figure 2: Independent retry owners can multiply load instead of sharing one operation budget.*

The caller should pick its business action from the final failure category:

- For a permanent request failure, correct the request.
- For an uncertain write, reconcile with the service.
- For a rate-limit outcome, reduce demand.
- For exhausted availability, report that the service stayed unavailable.

The wrapper records an event for each attempt. Each event shows the status or timeout category, the delay it chose and the final outcome. These events don't need request bodies or credentials to explain this local trace.

## Diagnose the policy from evidence

Table 3 links planted defects to the evidence that exposes them. A loop that succeeds in the end can still be wrong. It may have gone over the caller's budget, or it may have replayed a write blindly.

| Defect | Evidence | Repair |
|---|---|---|
| Every status gets retried | Several calls after a 401 | Sort out permanent failures before any wait |
| A POST is sent again after a timeout | Two calls with no replay contract from the service | Return an uncertain-write failure |
| The delay keeps growing | The ceiling goes past the cap | Apply the cap before picking the random wait |
| The last failure still sleeps | A wait comes after the attempts run out | Stop before working out another delay |
| Nested loops each own retries | Service calls go past the intended attempt limit | Give one owner the retries and the budget |
| The header is ignored | A 429 or 503 is replayed even though it carried a Retry-After hint | Honor the hint through a policy, or stop explicitly |

*Table 3: Request counts, elapsed time, and outcomes are stronger evidence than a successful final response alone.*

## Check your reasoning

<details><summary>Why is a transient status insufficient to authorize replay?</summary><p>The operation may have side effects. Only its service contract can show that repeating it is safe. A lost reply can leave a write's result unknown, even in a case where retrying a read would be fine.</p></details>

<details><summary>How should a full-jitter test handle randomness?</summary><p>Inject the random sampler, which lets the test control it. Check the zero and ceiling edges, the ceiling for each attempt and the cap. Use a fixed midpoint for a worked trace, and don't treat that midpoint as the production schedule.</p></details>

<details><summary>Does passing the remaining time as a timeout prove a strict deadline?</summary><p>No. The sender and its transport have to enforce the timeout themselves. This synchronous wrapper limits further scheduling and rejects late results. It can't cancel a call that ignores its timeout, and it can't undo a write that already finished.</p></details>

## References

Expanded from Day 3 of the [local integrations source](../../../../../crash_courses/resilient_integrations_crash_course.html). Injected time/randomness, explicit stable errors, the late-result guard, and local HTTP simulator are additions.

Primary references checked 8 December 2026: [HTTP idempotent-method semantics](https://www.rfc-editor.org/rfc/rfc9110.html#section-9.2.2) and [HTTPX timeout distinctions](https://www.python-httpx.org/advanced/timeouts/).
