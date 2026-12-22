---
title: "Own the client lifecycle and operation budget"
subtitle: "Return validated results or stable errors while keeping phase limits separate from elapsed time."
track: Engineering crash courses
module_group: Resilient API Integrations
module_code: R02
module_name: Own the client lifecycle and operation budget
lesson: 1
lessons: ["Own the client lifecycle and operation budget"]
level: intermediate
reading_time: "12 min"
source: "Resilient Integrations source; expanded course checkpoint"
author: Sourav Banerjee
last_updated: "22 December 2026"
tags: [HTTP, Python, reliability]
---

## A successful response can still violate the caller contract

Your code asks the ticket service for one ticket. The service replies with 200, which means success. But the body holds a list, and your code expected a single ticket object. When your code calls dictionary methods on that list, it fails with an error that has nothing to do with tickets, and that error leaks into your business logic.

A reusable client has more jobs than opening a connection. It has to check the reply, close its resources when it's done and put a limit on how much more work it will do.

A **client wrapper** is the code that holds the settings for one service and turns low-level transport details into something the caller can rely on, called the caller contract. For example, the caller asks for a ticket and gets back either a ticket or a clear, stable error. A **schema** lists the fields a reply must have and the type of each one. In this course, a ticket is valid when it's an object with a nonempty string ID, a nonempty string title and a status of open or closed. Extra optional fields the client doesn't know about are ignored. A missing required field, a wrong type or broken JSON all become one stable bad-response error.

> **What you'll learn**
>
> - Own one HTTP client that you reuse and then close, with safe request settings.
> - Tell apart the connect, read, write and pool timeouts from one overall time budget.
> - Check replies and return stable errors without leaking reply bodies or credentials.

## Reuse a client with an explicit lifetime

A client can keep its connections open and ready for later calls. The wrapper sets the things that stay the same once: the base URL, the Bearer credentials, the default timeouts and the request ID, which the wrapper owns. Figure 1 shows the client's lifetime.

```mermaid
flowchart LR
    O["Open client"] --> A["First call"]
    A --> B["Later call"]
    B --> C["Close resources"]
```

*Figure 1: A reusable client has a defined owner and a defined close operation.*

The caller either opens the client with a context manager (Python's `with` block), which closes it at the end, or calls close itself. If code tries to use the client after it's closed, the reference code rejects the call with a stable unavailable error.

Reusing a client makes **connection pooling** possible. That means open connections are kept in a pool, and later calls can reuse them instead of opening new ones. A deterministic mock can't show that a physical connection was really reused, though. The local (loopback) teaching server isn't a pooling benchmark either.

For comparison, a one-off request opens its own resources and closes them when it's done. Figure 2 shows two separate calls made that way.

```mermaid
flowchart LR
    A["Open for call"] --> B["Request and close"]
    B --> C["Open for next"]
    C --> D["Request and close"]
```

*Figure 2: Per-call ownership is suitable for an isolated script but repeats client setup across calls.*

Use a reusable client when an integration makes many calls with the same settings, like looking up several tickets in a row. A one-off request can suit a throwaway probe script. Either way, closing stays explicit. This course doesn't measure which approach performs better.

## Protect the service and identity boundary

The wrapper owns two things the caller can't change: authentication and the outgoing correlation ID. The base URL must use HTTP or HTTPS, and it can't contain credentials, a query string or a fragment. Every operation uses a path relative to that same service. Custom headers can't replace the Authorization header or the request ID, and automatic redirects are turned off. Together, these rules stop a small configuration mistake from quietly sending the request somewhere else.

A **request ID** is a label that ties all of one operation's attempts to the diagnostic records about them. If a later session retries a ticket lookup, every attempt carries the same request ID, and you can find all of them in the logs. The ID isn't secret, and it must never hold a customer's email, a raw ticket title or a token.

The wrapper only accepts certain characters in a request ID, which blocks malformed values. A character check can't prove the value is free of sensitive data, though. Choosing a safe value is still up to the operator.

The simulator uses made-up read and write tokens. In production, load credentials from the application's secret configuration and follow the provider's auth contract. This course doesn't implement credential rotation or a refresh-token workflow.

## Bound phases without claiming a hard deadline

HTTPX, the Python HTTP library used here, splits a request's timeout into four phases. Table 1 keeps the source's default values and explains what each one limits.

| Phase | Source default | Meaning |
| --- | --- | --- |
| Connect | 2 seconds | Longest time to open a connection |
| Read | 8 seconds | Longest wait for the next piece of response data |
| Write | 5 seconds | Longest wait to send the next piece of request data |
| Pool | 2 seconds | Longest wait for a free connection from the pool |

*Table 1: These are phase limits rather than a single total request deadline.*

An **operation budget** is the total time the caller gives one operation from start to finish. It covers the request itself, the checks on the reply that come after it, and any retries or waits that later sessions add.

The wrapper notes the start time on a monotonic clock, a clock that only moves forward and ignores changes to the system time. Before sending, it clamps every phase limit to the time left in the budget. Clamping means cutting a limit down so it's never larger than the time left. After the reply arrives and passes its checks, the wrapper looks at the clock again and rejects the result if it came in late.

Suppose a call has one second of budget left (an illustrative number). Each of the four phase limits drops to at most one second. With the Table 1 defaults, read drops from 8 seconds to 1, write from 5 to 1, and connect and pool from 2 to 1.

The request can still pass through several phases, one after another. A read timeout also measures inactivity, meaning how long the server goes quiet, rather than how long the whole response takes. A server that sends a little data every half second never trips a one-second read timeout. Clamping can't promise the operation will really return within one second.

This wrapper is synchronous, which means each call blocks until it finishes. It limits how much time each step gets and rejects late results. It can't force a slow sender to stop, and it can't undo a write that already happened. Strict cancellation needs an execution and transport design that enforces one overall deadline.

The caller still has to handle an uncertain write. Picture a ticket creation where the service saves the ticket just as the budget runs out. The caller sees a failure, but the ticket exists. That's the same kind of unknown outcome you met in R01.

## Decode and classify once

In R02, each request makes exactly one attempt. The wrapper turns HTTPX timeout exceptions into LegacyTimeout and other HTTP errors into LegacyUnavailable. Failed statuses map to one of these categories: authentication, permission, not found, conflict, rate limit, unavailable or bad response.

When the reply is valid JSON, the wrapper checks two more things in order. First, the JSON must be an object. Second, it must have the required fields for that operation.

Table 2 follows a reply through those checks. There's no retry loop in this session.

| Received result | Wrapper decision | Caller sees |
| --- | --- | --- |
| 200, a ticket plus an extra optional field | Keep the required fields and ignore the extra one | The standard (canonical) ticket |
| 200, title missing | Fails the required-field check | LegacyBadResponse |
| 200, broken JSON or a list | Fails decoding or the shape check | LegacyBadResponse |
| 401 or 403 | Keep the status category | Authentication or permission error |
| Read timeout | Keep the transport category | LegacyTimeout |
| Valid ticket that arrives after the budget ran out | Reject the late result | LegacyBudgetExceeded |

*Table 2: HTTP success, JSON syntax, schema validity and elapsed time are separate checks.*

This session also supplies a raw sender for R03. It returns the reply without raising an error on a bad status, because the retry owner in R03 has to see that status and classify it. Don't put a second retry loop inside this sender. And don't throw away the status details before the retry policy sees them.

## Diagnose the boundary that failed

Each failure points at a different fix. A closed-client error means the client's lifecycle needs repair, such as code that uses the client after closing it. A schema error means you should inspect the contract, for example a required field the reply no longer contains. A phase timeout means you need evidence about which phase timed out and what state the service was in. A late success means you need to look at the budget.

Treating every failure as "just retry" hides these differences. It can also repeat writes, like creating a second ticket, and it wastes the caller's time.

## Check your reasoning

<details><summary>Why can a 200 still become a bad-response error?</summary><p>The reply must also decode into the required object and have every required field with the right type. A 200 status on its own doesn't mean your application can use the data.</p></details>
<details><summary>Does a one-second read timeout bound the total operation to one second?</summary><p>No. It limits how long a single read can sit idle with no data arriving. The synchronous wrapper checks elapsed time separately and rejects late results, but it can't guarantee that all in-flight work gets cancelled.</p></details>
<details><summary>Why must the raw sender leave status classification to the retry owner?</summary><p>The retry policy needs the status it received, plus any hint headers, to decide whether another attempt is allowed. A loop inside the sender would also create a second retry owner.</p></details>

## References

Expanded from Day 2 and its incomplete client fragment in the [local integrations source](../../../../../crash_courses/resilient_integrations_crash_course.html). Lifecycle closure, shape validation, request-ID ownership and the declared synchronous budget policy complete that fragment. See the [lab](../lab/README.md) for implementation and physical timeout checks.

Primary references checked 8 December 2026: [HTTPX client ownership](https://www.python-httpx.org/advanced/clients/) and [HTTPX timeout phases](https://www.python-httpx.org/advanced/timeouts/).
