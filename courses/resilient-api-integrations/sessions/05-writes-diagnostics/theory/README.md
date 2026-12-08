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
reading_time: "10 min"
source: "Resilient Integrations source; expanded course checkpoint"
author: Sourav Banerjee
last_updated: "8 December 2026"
tags: [HTTP, Python, reliability]
---

## The second request must represent the same operation

A creation request commits a ticket but its response times out. A client that invents a new key for the next attempt identifies a different operation. The service can then create two tickets while correctly honoring both keys.

An **idempotency key** identifies one intended operation under a service-defined contract. The service must recognize the key, compare the payload and retain the outcome. Client headers alone cannot establish any of those behaviors.

> **What you'll learn**
>
> - Distinguish unsupported write replay from a service-backed key contract.
> - Preserve key, payload and scope across attempts and expose stable final errors.
> - Record bounded attempt/final evidence while keeping sensitive content out of diagnostics.

## Stop unsupported uncertain writes

Without cooperation, each POST can create another ticket. Figure 1 shows why the client stops after the first uncertain response.

```mermaid
flowchart LR
    C["Creation request"] --> S["Commit ticket"]
    S --> L["Lose response"]
    L --> R["Stop and reconcile"]
```

*Figure 1: An unsupported write needs reconciliation after a lost response.*

The caller might query an operation receipt or search a documented business identifier before deciding what to do next. Those are proposed reconciliation mechanisms, not interfaces implemented by this toy service. A successful first write still returns normally. The unsafe case arises when another attempt would be needed without an established replay contract.

## Reuse a supported key and payload

The fictional service scopes keys by authenticated principal, method and route. A first supported key stores a payload fingerprint and its created result under the same in-process lock as the effect. Reusing that key and payload returns the saved result. Reusing it with a different payload returns 409. Figure 2 shows the supported lost-response case.

```mermaid
flowchart LR
    A["Key and payload"] --> B["Commit and remember"]
    B --> C["Lose response"]
    C --> D["Replay returns stored result"]
```

*Figure 2: Service cooperation lets two calls produce one ticket effect.*

The client marks a write replay-safe only when support is explicitly enabled and a valid key is present. The default is conservative. A key on an unsupported service does not authorize replay. A supported service without a key also leaves an uncertain write unsafe.

Table 1 states the local teaching contract, including its limits.

| Condition | Service behavior | Client implication |
| --- | --- | --- |
| First key and payload | Create and retain result | Preserve both across attempts |
| Same scoped key and payload | Return retained result | One effect across the retry |
| Same scoped key, changed payload | 409 conflict | Reconcile or correct caller intent |
| Different key | New operation | It can create another ticket |
| Service process restarts | In-memory keys are lost | No cross-restart durability promise |

*Table 1: Key scope, payload equality and retention determine the replay guarantee.*

A production design needs a documented retention window, durable atomic storage, concurrency behavior, account scope and conflict rules. These are service requirements a candidate can propose. The local lock and dictionary demonstrate the mechanism without proving production reliability or exactly-once execution.

## Translate final policy failures for callers

The retry owner returns a response or a policy error. The wrapper translates final outcomes into stable categories such as timeout, budget, rate-limit, unavailable, authentication, permission, conflict, bad response and unsafe write. It retains attempt count, status when known and the non-secret request ID.

A hinted response that cannot be parsed stops as a rate-limit policy failure. A hint that cannot fit the caller budget stops as a budget failure. An exhausted selected read timeout remains a timeout. A 401 remains an authentication failure instead of disappearing into a generic exhausted-retry message.

This translation belongs at the client boundary. Business logic should not import HTTPX exception details or parse raw exception strings to decide whether to reconcile a ticket. Input validation and local file errors remain separate from HTTP outcomes.

## Record attempts and final results with an allowlist

An **allowlist** emits only approved fields. It avoids the cleanup burden of logging an entire request and trying to redact every possible secret afterward. Each attempt records service, method, route template, request ID, status, attempt number, delay, duration and category/outcome. Each operation ends with one final event.

The route template is /tickets/{id}, not a raw URL containing identifiers or query values. The event contract excludes Authorization, tokens, idempotency keys, raw bodies, titles and exception text. Service/request identifiers must be chosen as non-secret values. A safe-character expression cannot detect sensitive content disguised as a valid identifier.

Table 2 separates diagnostic events from aggregate counters in an illustrative 503 then 200 lookup.

| Evidence | Value | Purpose |
| --- | --- | --- |
| Attempt events | Retry, then success | Explain individual decisions |
| Final event | Success with two attempts | Describe caller outcome |
| Request counter | Two | Count actual service calls |
| Retry counter | One | Count extra attempts |
| Operation counter | One | Count wrapper operations |
| Status counters | One 5xx, one 2xx | Describe received classes |

*Table 2: An operation can succeed after a failed attempt without erasing that attempt.*

The capstone stores these metrics separately from events. It does not scrape its log text to reconstruct counters. Durations are observed elapsed time under the selected clock. Fake-clock examples test arithmetic and are not measured service latency. Per-page operations each receive their own final event, while a collection can span several operations.

## Diagnose a case from safe evidence

After a supported post-commit timeout, expect two calls, one effect, one retry and a final success. After an unsupported timeout, expect one call, one effect and a final unsafe-write failure. If logs contain a title or token sentinel, fix event construction even if all network behavior is correct.

A transport-success attempt can still end in a schema failure. The attempt records the received status, while the final event records bad_response. Keeping both explains why a 200 did not become a usable ticket.

## Check your reasoning

<details><summary>Why must a retry retain the original operation key?</summary><p>A new key denotes a new operation under this contract. The service can legitimately create another ticket. Reuse the same supported key and identical payload across attempts.</p></details>
<details><summary>What must be known before marking a write replay-safe?</summary><p>The service must support the key contract, including scope, payload comparison and retention. A header alone provides no evidence that the service recognizes it.</p></details>
<details><summary>Why keep metrics separate from logs?</summary><p>Metrics count operations and calls directly. Logs explain individual decisions using bounded fields. Parsing log text couples counting to formatting and risks confusing attempts with final operations.</p></details>

## References

Expanded from Day 5, Day 6 write requirements and logging fields in the [local integrations source](../../../../../crash_courses/resilient_integrations_crash_course.html). The scoped in-memory key contract, sentinel checks and exact metric semantics are authored additions. Implementation and diagnostic experiments are in the [lab](../lab/README.md).

Primary reference checked 8 December 2026: [HTTP idempotent-method semantics and non-idempotent retry caution](https://www.rfc-editor.org/rfc/rfc9110.html#section-9.2.2). The simulator's POST key behavior is its own declared contract, not a guarantee supplied by HTTP.
