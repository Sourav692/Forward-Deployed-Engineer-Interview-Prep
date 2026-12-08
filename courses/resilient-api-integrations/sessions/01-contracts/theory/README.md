---
title: "Classify failures before repeating requests"
subtitle: "Use the caller action and write outcome to decide what can happen next."
track: Engineering crash courses
module_group: Resilient API Integrations
module_code: R01
module_name: Classify failures before repeating requests
lesson: 1
lessons: ["Classify failures before repeating requests"]
level: intermediate
reading_time: "10 min"
source: "Resilient Integrations source; expanded course checkpoint"
author: Sourav Banerjee
last_updated: "8 December 2026"
tags: [HTTP, Python, reliability]
---

## A timeout leaves the ticket outcome unknown

A ticket service accepts a creation request, commits the ticket and loses the response. The client sees a timeout. Repeating the request can create another ticket even though the caller intended one business action. A failure policy starts by identifying what is known about the service effect.

An **integration contract** describes accepted inputs, returned fields, failure categories and side effects. A **transport failure** means the client did not obtain a usable exchange. An **HTTP status** describes a received response. A **payload failure** means a response arrived but its data violates the expected contract. These observations require different caller actions.

> **What you'll learn**
>
> - Classify transport, status, data, authentication and permission failures.
> - Separate credential repair from permission changes and transient recovery.
> - Explain why an uncertain write needs reconciliation or server-supported replay.

All tickets, tokens and timing examples in this course are fictional. The local simulator demonstrates a declared teaching contract. It does not implement production authentication or durable storage.

## Map the boundaries of one request

The **caller** owns the business action, such as creating one support ticket. A client wrapper sends the request. A gateway may reject it before the service runs. The service may update state before sending its reply. Figure 1 separates those boundaries.

```mermaid
flowchart LR
    C["Business caller"] --> W["Client wrapper"]
    W --> G["Gateway"]
    G --> S["Ticket service stores ticket"]
    S -->|Response| W
```

*Figure 1: A missing response does not identify the last completed server action.*

A received 503 might come from a gateway or the application. A connection failure might happen before a request reaches the service. A read timeout can happen after the service has committed a change. Preserve the observed category and correlation evidence instead of claiming knowledge the client does not have.

A **read** retrieves data. A **write** changes state. Before using an unfamiliar endpoint, identify its method, route, required fields, authentication, permissions, success shape and possible side effects. Method names guide reasoning, but the actual service contract establishes replay safety.

## Choose the caller action from evidence

The source's quick reference separates transient recovery from request and data repair. Table 1 makes that decision explicit for this course. The selected transient policy is deliberately narrower than every possible service policy.

| Observation | Caller action | Automatic repetition here |
| --- | --- | --- |
| 2xx with valid required fields | Return the decoded result | None needed |
| 401 with expired-credential evidence | Renew credentials through a separate auth flow | No transient loop |
| 401 with invalid or absent credentials | Replace or supply credentials | No transient loop |
| 403 | Resolve permission or account scope | No |
| 404 | Check route and identifier | No |
| 409 | Reconcile the conflicting operation | No |
| 408, 429, 502, 503 or 504 | Consider bounded recovery and operation safety | Only when replay is safe |
| Selected connect/read timeout | Stop writes conservatively. A read timeout leaves the effect unknown | Only when replay is safe |
| Other transport failure or excluded status | Investigate under a service-specific policy | No default retry |
| Invalid JSON or required field/type | Reject the response contract | No |

*Table 1: The same business operation can require credential repair, reconciliation or bounded recovery.*

An HTTP 500 is excluded by this exercise's selected status policy. That means the configured wrapper stops, not that a 500 is permanently unrecoverable in every service. A generic connection error can hide configuration or certificate problems. The reference stops rather than assuming every such error is transient.

A status alone does not distinguish an expired credential from an invalid one. The fictional simulator supplies an explicit reason for diagnosis. Real integrations need the provider's documented auth error and renewal rules. Do not blindly refresh credentials forever, and do not treat a 403 as a signal to try the same token again.

## Trace a lost write response

An **uncertain outcome** means the caller cannot establish whether the intended effect occurred. **Reconciliation** checks service state or an operation receipt before deciding whether a new operation is needed. Table 2 follows the simulator's post-commit timeout with idempotency disabled.

| Stage | Service evidence | Caller evidence |
| --- | --- | --- |
| Send creation request | Request arrives | One attempt started |
| Commit ticket | Side-effect counter becomes one | Still waiting |
| Lose response | Ticket remains stored | Read timeout |
| Classify result | One effect exists | Unsafe write outcome, no automatic second call |

*Table 2: The simulator exposes server state for learning, while the client only sees the timeout.*

A supported **idempotency contract** lets the service recognize repeated attempts for the same operation. R05 specifies key scope, payload matching and retained results. Adding a header to an unsupported endpoint does not establish that contract. Until cooperation is known, stop after an uncertain first write and return an explicit outcome that the business caller can reconcile.

## Keep failure classification separate from recovery

R01 classifies observations into actions. R02 builds a reusable client. R03 adds one bounded retry owner. R04 interprets service hints and resumes pages. Keeping the responsibilities explicit prevents an authentication branch, page collector and business caller from each adding independent retry loops.

The supplied classifier returns an action, an error category and a replay decision. It performs no sleeping or network retry. Its selected connect/read timeout policy aligns with R03. Other HTTPX timeout classes still become stable timeout errors later, while remaining outside this retry selection.

## Check your reasoning

<details><summary>What does a read timeout prove about a creation request?</summary><p>It proves the client did not obtain the response in time. The service may already have committed the ticket. An unsupported write must stop for reconciliation rather than assume no effect occurred.</p></details>
<details><summary>What evidence distinguishes authentication from permission repair?</summary><p>A 401 requires checking credentials and the provider's auth details. A 403 indicates a permission decision. The same transient request repeated with unchanged credentials does not repair either condition.</p></details>
<details><summary>Why can an excluded failure still recover later?</summary><p>Exclusion describes this wrapper's configured policy. A service-specific policy may establish safe recovery for another status or transport failure, but that requires evidence and bounded behavior.</p></details>

## References

Adapted from Day 1, outcomes and the quick reference of the [local integrations source](../../../../../crash_courses/resilient_integrations_crash_course.html). Explicit auth scenarios, simulator state and stable classifier output are authored additions. Commands and independent checks are in the [lab](../lab/README.md).

Primary reference checked 8 December 2026: [HTTP semantics, including status and idempotent methods](https://www.rfc-editor.org/rfc/rfc9110.html).
