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
reading_time: "12 min"
source: "Resilient Integrations source; expanded course checkpoint"
author: Sourav Banerjee
last_updated: "22 December 2026"
tags: [HTTP, Python, reliability]
---

## A timeout leaves the ticket outcome unknown

Your code asks a ticket service to create a support ticket. The service gets the request, saves the ticket and sends back a reply. On the way back, the reply gets lost. All your code sees is a timeout.

Now you have a problem. If you send the same request again, you might end up with two tickets, even though the user asked for one. Before deciding what to do after any failure, first work out what you really know about what happened on the server.

An **integration contract** is the agreement between your code and a service: which inputs it accepts, which fields it sends back, which kinds of failure it can report and what it changes on its side (its side effects). A **transport failure** means your code never got a usable exchange, like a connection that never opened or a reply that never arrived. An **HTTP status** is the code on a reply that did arrive, such as 200, 404 or 503. A **payload failure** means a reply arrived, but the data inside it breaks the contract, like broken JSON or a missing required field.

These are four different situations. Each one calls for a different move from the caller.

> **What you'll learn**
>
> - Tell apart transport, status, data, authentication and permission failures.
> - Know when to fix a credential, when to fix a permission and when a short, limited retry can help.
> - Explain why a write with an unknown outcome needs a check of server state, or a replay the server explicitly supports.

All tickets, tokens and timings in this course are made up. The local simulator follows a small teaching contract written for this course. It does not implement real authentication or durable storage.

## Map the boundaries of one request

One request passes through several hands, and it can fail at any of them. The **caller** is the code that owns the business action, here "create one support ticket". The **client wrapper** is the code that sends the HTTP request. A **gateway** sits in front of the service and can reject the request before the service sees it. The **service** may save the ticket before it sends its reply. Figure 1 shows those hops.

```mermaid
flowchart LR
    C["Business caller"] --> W["Client wrapper"]
    W --> G["Gateway"]
    G --> S["Ticket service stores ticket"]
    S -->|Response| W
```

*Figure 1: A missing response does not identify the last completed server action.*

The same symptom can come from different places. A 503 reply might come from the gateway or from the application behind it. A connection failure might happen before the request reaches the service. Then nothing changed. A read timeout can happen after the service has already saved the ticket. Then something did change, and the client can't see it.

The safe habit is to record what you observed: the failure category plus any correlation evidence, such as a request ID. Don't claim knowledge the client doesn't have.

One more split matters here. A **read** fetches data and changes nothing. A **write** changes state on the server, like creating a ticket. Before you call an endpoint you don't know, find out its method, route, required fields, authentication, permissions, what a success reply looks like and what side effects it has. The HTTP method gives you a hint (a GET is normally a read). Only the service's real contract tells you whether it is safe to send the request again.

## Choose the caller action from evidence

Once you know what you observed, you can pick the caller's next move. The source's quick reference splits failures into two groups: temporary trouble that may clear up by itself, and problems where the request or the data has to be fixed first. Table 1 spells out that decision for this course. Its retry policy is deliberately narrower than what some services allow.

| What you observed | What the caller should do | Repeat automatically here? |
| --- | --- | --- |
| 2xx with all required fields valid | Use the decoded result | Not needed |
| 401 with evidence the credential expired | Get a fresh credential through a separate auth flow | No, not in the retry loop |
| 401 with a wrong or missing credential | Fix or supply the credential | No, not in the retry loop |
| 403 | Sort out the permission or account scope | No |
| 404 | Check the route and the ID | No |
| 409 | Resolve the conflict with the existing operation | No |
| 408, 429, 502, 503 or 504 | Consider a limited number of retries, if the operation is safe to repeat | Only when replay is safe |
| Connect or read timeout (the two this course selects) | Stop writes to stay safe. After a read timeout the effect is unknown | Only when replay is safe |
| Any other transport failure, or a status outside this list | Investigate with a policy written for that service | No default retry |
| Broken JSON, or a missing or wrong-type required field | Reject the reply because it breaks the contract | No |

*Table 1: The same business operation can require credential repair, reconciliation or bounded recovery.*

Two rows need a closer look. An HTTP 500 is left out of this course's retry list on purpose. Our wrapper stops on a 500, but that doesn't mean a 500 can never recover in any service. A generic connection error is similar. It can hide a setup problem, such as a wrong hostname or a bad certificate, and retrying won't fix either. The reference code stops instead of assuming every such error is temporary.

Auth failures need care too. A 401 on its own doesn't tell you whether the credential expired or was never valid. In this course, the made-up simulator adds an explicit reason, which is how you can tell them apart. A real provider documents its own auth errors and renewal rules, and you have to follow those. Never refresh credentials in an endless loop. A 403 means the service knows who you are and has decided you aren't allowed. Sending the same token again won't change that decision.

## Trace a lost write response

Now walk through the opening story one step at a time. Two terms first. An **uncertain outcome** means the caller can't tell whether the intended effect happened. **Reconciliation** means checking the service's state, or a receipt for the operation, before deciding whether a new operation is needed. Table 2 follows the simulator's "timeout after the save" case with idempotency switched off.

| Stage | What the service knows | What the caller knows |
| --- | --- | --- |
| Send the create request | Request arrives | One attempt started |
| Save the ticket | Side-effect counter becomes 1 | Still waiting |
| Reply gets lost | Ticket stays saved | Read timeout |
| Classify the result | One ticket exists | Write outcome unknown. No automatic second call |

*Table 2: The simulator exposes server state for learning, while the client only sees the timeout.*

The two columns disagree. The service holds one ticket, while the caller holds only a timeout. A blind retry here would leave the service with two tickets.

An **idempotency contract** fixes this when the service supports one. It lets the service recognise repeated attempts at the same operation and do the work only once. R05 covers the details: what the key is scoped to, how the payload is matched and how results are kept. Adding an idempotency header to an endpoint that doesn't support it does nothing, because the service has to agree to honour it. Until you know the service cooperates, stop after an uncertain first write. Return a clear "outcome unknown" result that the business caller can reconcile.

## Keep failure classification separate from recovery

The course splits the work into pieces, and each piece has one job:

- **R01** (this session): sort each observation into an action.
- **R02**: build a reusable client.
- **R03**: add one retry loop with a fixed limit, owned by one place.
- **R04**: read the service's hints, such as how long to wait, and resume paged results.

Clear owners prevent a common mess. Without them, the auth code, the page collector and the business caller can each add their own retry loop, and nested loops multiply the number of requests sent.

The classifier in this session returns three things: an action, an error category and a decision on whether replay is allowed. It never sleeps and never retries over the network. That work belongs to R03. Its choice of which timeouts to retry (connect and read) matches R03's. HTTPX raises other timeout types as well. Those still become a stable timeout error later in the course, but they stay outside this retry selection.

## Check your reasoning

<details><summary>What does a read timeout prove about a creation request?</summary><p>Only that your code didn't get the reply in time. The service may already have saved the ticket. If the endpoint doesn't support safe replay, stop and reconcile instead of assuming nothing happened.</p></details>
<details><summary>What evidence distinguishes authentication from permission repair?</summary><p>A 401 tells you to check the credential and the provider's auth details. A 403 means the service made a permission decision. Sending the same request again with the same credentials fixes neither one.</p></details>
<details><summary>Why can an excluded failure still recover later?</summary><p>"Excluded" describes the policy this wrapper chose, not a rule of HTTP. A policy written for a specific service may show that another status or transport failure is safe to retry. That still needs evidence and a fixed limit on attempts.</p></details>

## References

Adapted from Day 1, outcomes and the quick reference of the [local integrations source](../../../../../crash_courses/resilient_integrations_crash_course.html). Explicit auth scenarios, simulator state and stable classifier output are authored additions. Commands and independent checks are in the [lab](../lab/README.md).

Primary reference checked 8 December 2026: [HTTP semantics, including status and idempotent methods](https://www.rfc-editor.org/rfc/rfc9110.html).
