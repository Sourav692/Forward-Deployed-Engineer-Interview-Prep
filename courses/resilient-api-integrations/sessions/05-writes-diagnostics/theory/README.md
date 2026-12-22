---
title: "Make writes replay-safe and failures diagnosable"
subtitle: "Use a declared service key contract and bounded evidence instead of repeating uncertain effects."
track: Engineering crash courses
module_group: Resilient API Integrations
module_code: R05
module_name: Make writes replay-safe and failures diagnosable
lesson: 1
lessons: ["Make writes replay-safe and failures diagnosable"]
level: intermediate
reading_time: "12 min"
source: "Resilient Integrations source; expanded course checkpoint"
author: Sourav Banerjee
last_updated: "22 December 2026"
tags: [HTTP, Python, reliability]
---

## The second request must represent the same operation

Your code asks the ticket service to create a ticket. The service saves it, but the reply times out on the way back. Your code can't see that the ticket exists, and it wants to try again.

If the client makes up a new key for the next attempt, that new key names a different operation. The service then creates a second ticket. The service behaves correctly here. It honored two keys, and each key asked for one ticket.

An **idempotency key** is a value that names one intended operation, under rules the service defines. For example, "create this one support ticket" gets one key, and every attempt at that same ticket carries that same key. For this to work, the service has to do three things: recognize the key, compare the payload (the data in the request) with what it saw before and keep the outcome. A header sent by the client can't make the service do any of those things.

> **What you'll learn**
>
> - Tell apart a write the service won't safely replay from one backed by a service key contract.
> - Keep the key, payload and scope the same across attempts, and give callers stable final errors.
> - Record a fixed, limited set of facts about each attempt and the final result, and keep sensitive content out of diagnostics.

## Stop unsupported uncertain writes

Start with a service that offers no help. Without its cooperation, every POST can create another ticket. Figure 1 shows why the client stops after the first response it can't trust.

```mermaid
flowchart LR
    C["Creation request"] --> S["Commit ticket"]
    S --> L["Lose response"]
    L --> R["Stop and reconcile"]
```

*Figure 1: An unsupported write needs reconciliation after a lost response.*

Instead of sending the write again, the caller reconciles. **Reconciliation** means checking the service's state before deciding what to do next. The caller might look up a receipt for the operation, or search by a business identifier the service documents.

Those are ways you could propose to reconcile. The toy service in this course doesn't implement them.

A first write that succeeds still returns normally. Nothing changes there. The risk appears only when you'd need another attempt and no replay contract has been set up.

## Reuse a supported key and payload

Now take a service that does cooperate. In this made-up service, a key's **scope** is the authenticated principal (who is calling), the method and the route. The same key string from two different callers counts as two different keys.

The first time the service sees a supported key, it stores a **payload fingerprint** with the ticket it created. A payload fingerprint is a compact value computed from the payload, which lets the service check later whether a new payload is identical. The service saves this record under the same in-process lock it uses to create the ticket. Inside this one process, the ticket and its record happen as one step.

Send the same key and the same payload again, and you get the saved result back with no new ticket. Send the same key with a different payload, and you get a 409 conflict. Figure 2 shows the lost-reply case with a supported key.

```mermaid
flowchart LR
    A["Key and payload"] --> B["Commit and remember"]
    B --> C["Lose response"]
    C --> D["Replay returns stored result"]
```

*Figure 2: Service cooperation lets two calls produce one ticket effect.*

The client treats a write as **replay-safe** (safe to send again) only when two things are true. Support must be explicitly switched on for that service, and a valid key must be present. Anything else counts as unsafe by default. A key sent to a service that doesn't support keys gives you no permission to replay. A supported service called without a key also leaves an uncertain write unsafe.

Table 1 lays out the teaching contract used here, limits included.

| Condition | Service behavior | Client implication |
| --- | --- | --- |
| First key and payload | Creates the ticket and keeps the result | Keep both the same on every attempt |
| Same scoped key and payload | Returns the kept result | The retry still adds up to one ticket |
| Same scoped key, changed payload | 409 conflict | Reconcile, or fix what the caller meant to send |
| Different key | Treated as a new operation | It can create another ticket |
| Service process restarts | Keys held in memory are gone | No promise that keys survive a restart |

*Table 1: Key scope, payload equality and retention determine the replay guarantee.*

A real production design needs more than this. The service has to document how long it keeps keys (the retention window), store them in durable storage with atomic writes, define what happens when requests arrive at the same time, scope keys to the account and spell out its conflict rules. These are service requirements you can propose in an interview. The local lock and dictionary show how the mechanism works. They don't prove production reliability, and they don't give you exactly-once execution.

## Translate final policy failures for callers

The **retry owner** is the part of the client that decides whether to try again. When it finishes, it hands back either a response or a policy error. The wrapper then turns that final outcome into a stable category: timeout, budget, rate-limit, unavailable, authentication, permission, conflict, bad response or unsafe write. With the category, it keeps the attempt count, the status code when one is known and the request ID, which isn't secret.

Each final failure keeps its real cause. Say a response carries a hint about when to retry, and the client can't parse it. That stops as a rate-limit failure. If the hint asks for a wait longer than the caller's time budget allows, it stops as a budget failure.

When the selected read timeout runs out and no attempts are left, the result stays a timeout. A 401 stays an authentication failure. It doesn't vanish into a generic "retries exhausted" message.

This translation belongs at the client boundary, the edge where your code meets HTTP. Business logic shouldn't import HTTPX exception types. It also shouldn't read raw exception strings to decide whether to reconcile a ticket. Input validation errors and local file errors stay separate from HTTP outcomes.

## Record attempts and final results with an allowlist

An **allowlist** means you log only fields you approved in advance. The other approach is to log the whole request and then try to scrub every possible secret out of it afterward. The allowlist saves you that cleanup.

For each attempt, the event records the service, method, route template, request ID, status, attempt number, delay, duration and category or outcome. Each operation ends with one final event.

A **route template** is the route with its variable parts left as placeholders. For example, the event logs /tickets/{id} in place of a raw URL that holds a real ticket ID or query values. The event contract leaves out the Authorization header, tokens, idempotency keys, raw bodies, ticket titles and exception text.

Service names and request IDs have to be chosen as values that are safe to show. A check that only allows safe characters can't protect you here. A sensitive value can still look exactly like a valid identifier.

Table 2 uses an example lookup that gets a 503 and then a 200. It separates the diagnostic events from the aggregate counters.

| Evidence | Value | Purpose |
| --- | --- | --- |
| Attempt events | Retry, then success | Explain each decision one at a time |
| Final event | Success with two attempts | Show what the caller got in the end |
| Request counter | Two | Count calls actually sent to the service |
| Retry counter | One | Count the extra attempts |
| Operation counter | One | Count operations the wrapper ran |
| Status counters | One 5xx, one 2xx | Show which classes of status came back |

*Table 2: An operation can succeed after a failed attempt without erasing that attempt.*

In the capstone, these **metrics** (the numeric counters) are stored apart from the events. The capstone never scrapes its own log text to rebuild the counters.

Durations are the elapsed time observed on whichever clock is selected. In examples that use a fake clock, durations test the arithmetic. They aren't measured service latency. When results come in pages, each page's fetch is its own operation with its own final event. A whole collection can span several operations.

## Diagnose a case from safe evidence

You can read a case from these safe fields alone. Take a supported key and a timeout after the ticket was saved. You should see two calls, one ticket, one retry and a final success. Now take the same timeout on an unsupported service. You should see one call, one ticket and a final unsafe-write failure.

A **sentinel** is a made-up marker value placed in a title or token to catch leaks. If a title or token sentinel shows up in the logs, fix how the events are built. That holds even when all the network behavior is correct.

An attempt can succeed at the transport level and still end in a schema failure. The attempt records the status it received, such as a 200. The final event records bad_response. Keeping both explains why a 200 didn't become a usable ticket.

## Check your reasoning

<details><summary>Why must a retry retain the original operation key?</summary><p>Under this contract, a new key means a new operation, and the service is right to create another ticket for it. Reuse the same supported key with the identical payload on every attempt.</p></details>
<details><summary>What must be known before marking a write replay-safe?</summary><p>The service has to support the key contract, including its scope, payload comparison and retention. A header on its own is no evidence that the service even recognizes it.</p></details>
<details><summary>Why keep metrics separate from logs?</summary><p>Metrics count operations and calls directly. Logs explain single decisions using a fixed set of fields. If you parse log text to count, your counts depend on the log format, and you risk mixing up attempts with final operations.</p></details>

## References

Expanded from Day 5, Day 6 write requirements and logging fields in the [local integrations source](../../../../../crash_courses/resilient_integrations_crash_course.html). The scoped in-memory key contract, sentinel checks and exact metric semantics are authored additions. Implementation and diagnostic experiments are in the [lab](../lab/README.md).

Primary reference checked 8 December 2026: [HTTP idempotent-method semantics and non-idempotent retry caution](https://www.rfc-editor.org/rfc/rfc9110.html#section-9.2.2). The simulator's POST key behavior is its own declared contract, not a guarantee supplied by HTTP.
