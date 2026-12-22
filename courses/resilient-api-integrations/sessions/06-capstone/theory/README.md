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
reading_time: "12 min"
source: "Resilient Integrations source; expanded course checkpoint"
author: Sourav Banerjee
last_updated: "22 December 2026"
tags: [HTTP, Python, reliability]
---

## A client that passes one recovery trace can still be unsafe

Picture a wrapper that gets a 503, tries again and returns a ticket. That looks like success. The same wrapper can still create a ticket twice, repeat a call the service has already refused, accept broken data, or give every page of a list a fresh time budget. One good retry doesn't prove the client is safe.

This capstone checks all of those behaviors together. It's an independent exercise, which means you build the client and defend it yourself.

The goal is a small ticket client with three operations. It reads one ticket, creates a ticket and collects a list of tickets that comes back in pages. Every call returns either a **canonical ticket**, the one standard ticket shape your callers rely on, or a **stable error**, a fixed, named error the caller can check for.

The policies you reviewed in earlier sessions come with the lab as explicit checkpoints. You write two pieces yourself. The **orchestration** is the code that wires those policies together for each operation. The **response adapter** is the code that turns the service's reply into a canonical ticket. You don't import a finished capstone solution.

> **What you'll learn**
>
> - Wire one retry owner together with shared time budgets, data validation and stable errors for the caller.
> - Check safe writes, auth failures, resume state and redacted diagnostic events together.
> - Review code you didn't write, and adapt to a changed response format without quietly breaking callers.

## Follow one operation through its owners

Figure 1 shows how the pieces fit. Each job has exactly one **owner**, the one place in the code that makes that decision.

The page collector fetches a list one page at a time. For each page, it calls the same request operation as everything else and hands it only the time that's left. It doesn't run a retry loop of its own.

```mermaid
flowchart LR
    C["Business operation"] --> O["Client orchestration"]
    O --> R["One retry owner"]
    R --> S["Raw send to ticket service"]
    R --> V["Validate, then return or final error"]
```

*Figure 1: Retry scheduling, transport and response validation have explicit owners.*

Before any call goes out, the client checks the configuration, the request identity, the destination and whether the write is safe to send. Each attempt then gets **clamped phase timeouts**. A phase timeout is the limit for one stage of a request, such as connecting or reading. Clamped means each limit is cut down to fit inside the time left in the caller's budget.

When a success reply arrives, the client decodes the JSON and checks the required fields. Then it checks the clock again. A valid reply that shows up late still fails, because the caller was promised an answer within a declared budget.

A **supported write** is one where the service offers an idempotency contract (R05), which lets it recognise a repeat. Every attempt of a supported write reuses the same key and the same payload. For an unsupported write with an uncertain outcome, the client stops after the first call.

If the body or schema of a reply is wrong, that error is final under this contract. The client doesn't retry it.

The wrapper also emits diagnostic events. It sends one attempt event for each real call it makes and one final event for each request operation, even when that operation fails.

## Evaluate observable behavior rather than internal shape

Table 1 lists what the client must do to pass. The tests only look at things you can see from outside the client. They count calls, check effects on the server, measure waits, read what the caller got back and inspect the saved state. They don't care how you split the work into helper functions.

A **sentinel** in the last row is a made-up marker value planted in the input. The test then searches every emitted event for it.

| What happens | What the tests must see |
| --- | --- |
| A read gets 503, 503, then 200 | Three calls, waits with limited random jitter, and a successful result |
| 401, 403 or a reply with an invalid schema | One call and the matching stable error |
| The service's wait hint is longer than the time left | No sleep and no extra request |
| A supported write loses its reply | The same operation is sent again, and the server applies it once |
| An unsupported write loses its reply | One call and an unsafe-write result |
| A page fetch fails after earlier pages succeeded | The page already committed is kept, and collection resumes from it |
| The reply arrives too late | A budget error, even if the status is 200 |
| A diagnostic sentinel is planted in the input | No token, key, body or title appears in any emitted event |

*Table 1: Recovery must preserve time, state and caller semantics together.*

**Deterministic** tests give the same result on every run. Here they fake the transport and inject elapsed time and chosen HTTPX faults. Separate tests use a real loopback connection, where the client talks to a server on the same machine. Those cover two cases a fake can't. One is a real read timeout. The other is a reply that's delayed after the server has already committed the change.

A mock gives you repeatable evidence about your policy. It can't prove how a real socket times out. The real teaching server has limits too. It isn't a benchmark for load, TLS, connection pooling or distributed concurrency.

## Adapt the changed response contract

The original service returns three fields: id, title and status. A changed version, used as a test fixture, returns ticket_id, title and status. The identifier has a new name.

The capstone handles this with an explicit version-two adapter. An **adapter** is a small piece of code that translates one response format into the shape your callers expect. This one maps ticket_id back to the canonical id. If a reply carries both identifiers and they disagree, the adapter rejects it as ambiguous.

Your callers keep getting the same canonical result. If the new identifier is missing, or the reply names a schema version the adapter doesn't support, the call fails. It doesn't guess an ID from some unrelated field.

Page items go through the same adapter before the client publishes them. Without that step, you could fix the single-ticket read and still leave pagination unable to handle version-two records.

Changing the page size from two to one is a second compatibility test. It works only because of how this simulator's cursor behaves. A **cursor** is the marker that tells the service where the next page starts. Here it points to a position inside an **immutable snapshot**, a fixed copy of the data that never changes. The position means the same thing whatever the page size is.

The **checkpoint** is the saved state that lets a collection resume (R04). Once a collection is complete, its state stays a saved snapshot. Returning it is a local read. The client doesn't re-check whether the caller still has permission, or whether the source has changed since.

The checkpoint's scope comes from the configured `principal`. That value is configuration the caller supplies. It isn't an authorization check. To collect fresh data, you have to pick a new state path on purpose.

## Review unfamiliar retry code

One exercise hands you a wrapper someone else wrote. It has an inner retry owner and an outer business loop around it. A failure fixture lets you count the total calls the service receives and trace where the deadline gets lost. Your job is to reproduce the defect, decide which part owns retries, and fix it while keeping the caller contract intact.

A useful review names four things. It names the trigger, the effect you observed, the requirement that was broken, and a regression check that would catch the bug next time.

Saying a loop looks inefficient carries little weight. Showing the numbers carries much more. Two outer starts each trigger three inner calls, which makes six calls under a policy meant to allow three. The worked repair sits in a separate reviewer key, outside the candidate module you work in.

## Defend the remaining production decisions

Passing the acceptance suite doesn't remove these limits:

- The client is synchronous, and it can't forcibly cancel all work that's already in flight.
- Its idempotency state lives in the simulator process and disappears with it.
- Its resume file assumes a single writer and a source snapshot that stays the same.
- Its quota hints coordinate only the current caller.

You can propose fixes such as durable idempotency storage, explicit cancellation, shared admission control, transactional collection state or provider-specific token renewal. Each proposal needs a failure model, which says what goes wrong and how the design copes, and a test plan.

There's also an optional circuit-breaker extension. A **circuit breaker** stops calls to a failing service for a while (open), lets a few probe calls through to test it (half-open), and goes back to normal traffic (closed). Build it only after the retry behavior works. You'd define the open, half-open and closed transitions, how probes use up the budget, and which final failures count toward opening. The core capstone doesn't implement a breaker.

The session timeboxes are the author's estimates. When an agent runs the materials, that shows they work. It doesn't show that a learner finished an independent interview attempt. Record your actual study time and any unaided assessment results separately, when you have them. For a separate, observed assessment, use the [cumulative mock](../../../interview/mock-interview.md) and [rubric](../../../interview/rubric.md). Their thresholds are provisional.

The [production discussion](../../../interview/production-discussion.md) asks how you reconcile an uncertain write before any repeat. It asks where a shared limiter belongs once you know the provider's quota scope. It also asks why moving the checkpoint file to shared storage doesn't give it leases. A **lease** is a time-limited claim that lets only one writer update the file. The [remediation map](../../../interview/remediation.md) points each weak objective to a further lab or card exercise.

## Check your reasoning

<details><summary>How does a page collection preserve one elapsed budget?</summary><p>It records one outer deadline at the start. Each page operation gets only the time that's still left, after counting earlier calls and waits. The request policy stays the only retry owner.</p></details>
<details><summary>Why adapt page items as well as a single-ticket response?</summary><p>Both operations return the same ticket type to the caller. If you update only the single-ticket route, collection can't validate or publish version-two records consistently.</p></details>
<details><summary>What evidence supports claiming safe write recovery?</summary><p>Show the server's documented key contract. Then show that the key and payload stayed the same, that two calls were observed after the lost reply, and that the server recorded one effect. Success on the client side alone can't prove how many effects happened.</p></details>

## References

The SDK, read/create operations and five source acceptance requirements expand Day 6 of the [local integrations source](../../../../../crash_courses/resilient_integrations_crash_course.html). Pagination, changed schema, unfamiliar-code review and independent evidence requirements are authored additions. See the [capstone lab](../lab/README.md) and its separate reference only after attempting the candidate task.

Primary references checked 8 December 2026: [HTTPX transport testing](https://www.python-httpx.org/advanced/transports/) and [HTTP retry semantics](https://www.rfc-editor.org/rfc/rfc9110.html#section-9.2.2).
