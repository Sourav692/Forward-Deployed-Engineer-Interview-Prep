---
title: "Honor service waits and resume page collection"
subtitle: "Keep hints, page progress and retries within explicit time and snapshot contracts."
track: Engineering crash courses
module_group: Resilient API Integrations
module_code: R04
module_name: Honor service waits and resume page collection
lesson: 1
lessons: ["Honor service waits and resume page collection"]
level: intermediate
reading_time: "10 min"
source: "Resilient Integrations source; expanded course checkpoint"
author: Sourav Banerjee
last_updated: "8 December 2026"
tags: [HTTP, Python, reliability]
---

## A page retry can repeat already published work

A collector receives the first two tickets, then fails while fetching the next page. Restarting from the beginning repeats work. Advancing the cursor before saving the records can lose data. The collector needs a stated source contract and one publication boundary for records and progress.

A **cursor** identifies where a service should continue a collection. A **snapshot** identifies the fixed source view for that collection. This course's fictional service returns both. Its cursor is opaque to the collector, and its snapshot contains five initial tickets. New writes do not enter that existing snapshot.

> **What you'll learn**
>
> - Interpret Retry-After values without extending the caller budget.
> - Explain local waiting, quota scope and coordination across workers.
> - Commit records and cursor together, then resume without duplicate publication under the stated contract.

## Interpret hints inside the existing retry owner

A **Retry-After hint** can be a delay in seconds or an HTTP date. The date needs wall-clock time for interpretation. The elapsed operation budget uses a monotonic clock. Keeping these clocks separate avoids treating a calendar timestamp as an elapsed duration.

The R04 adapter supplies a parsed delay to R03's existing loop. It does not add another loop. Replay safety and the attempt limit still apply. An unsupported write stops before any hint can authorize repetition.

Table 1 states this exercise's policy. The date examples use an illustrative wall clock at the Unix epoch.

| Hint | Interpretation | Decision |
| --- | --- | --- |
| Missing | No service delay supplied | Use existing full jitter |
| Unsigned integer 2 | Two seconds | Wait only if another call still fits |
| Date two seconds in the future | Two seconds from wall clock | Same budget guard |
| Date in the past | Zero seconds | Attempt limit still bounds repetition |
| Blank, negative, fractional or malformed | Invalid under this contract | Stop with an explicit hint failure |
| Two-second delay with one second left | Valid hint that cannot fit | Stop without sleeping or another call |

*Table 1: A valid service hint is still subordinate to safety and caller time.*

The parser bounds unusually large numeric hints and rejects invalid values. It never retries sooner than a valid future hint to squeeze a call into the deadline. With the optional adapter enabled, attempt exhaustion stops before computing a wait. Without it, the original R03 checkpoint preserves its explicit handoff behavior.

## Separate local waiting from shared quota coordination

A **quota scope** identifies which callers share a service limit, such as one credential or service account. A sleeping client delays its own next request. It cannot coordinate all other processes using the same account. The simulator's remaining and reset headers are service-defined diagnostic fields, not a universal rate-limit standard or a fleet-wide limiter.

For several workers sharing one quota, a candidate could propose coordinated admission, a shared queue or a token allocation policy. That extension needs concurrency, fairness and restart rules. This course implements one synchronous caller and records the observed hints without claiming cross-worker coordination.

## Publish one complete page transition

Figure 1 shows the single-writer publication boundary. Records, snapshot, next cursor and completion state live in one local JSON document.

```mermaid
flowchart LR
    F["Fetch current page"] --> V["Validate snapshot"]
    V --> M["Merge unique records"]
    M --> P["Write temporary state, then replace"]
    P --> F
```

*Figure 1: Resume state advances only with the records it describes.*

The collector loads and validates an existing document before making a request. Its scope must match the service origin and non-secret principal. Scope is caller-supplied configuration that keeps one caller's checkpoint from being reused by another. It is not an authorization check. The service still decides access on every request. Every returned page must retain the same snapshot. Exact duplicate records are accepted once by identifier. A repeated identifier with changed required content is a contract failure, not silent overwrite.

After validating a page, the collector writes a complete temporary document in the destination directory, flushes it, and atomically replaces the prior file. Until replacement succeeds, the prior published state remains authoritative. The guarantee covers process interruption under a single-writer, same-filesystem replacement contract. It does not promise power-loss durability, multiple writers or a distributed transaction.

Saving records and progress to independent files creates a gap: an interruption can publish one without the other. This exercise avoids that gap by publishing one document. A database-backed implementation could instead use a transaction, but would need its own schema and concurrency contract.

## Trace interruption and resume

Table 2 follows the five-ticket fixture with page size two. The collector treats cursor values as service-owned tokens.

| Event | Published records | Published next cursor | Resume behavior |
| --- | --- | --- | --- |
| First page succeeds | Tickets 1 and 2 | Second-page token | First page committed |
| Second fetch fails | Tickets 1 and 2 | Same token | No partial advancement |
| New client resumes | Tickets 1 through 4 | Third-page token | Continues from saved token |
| Final page succeeds | Tickets 1 through 5 | Null, complete | Later runs return saved records |

*Table 2: A failed fetch leaves the last committed page available for restart.*

Changing page size from two to one is supported by this simulator because its cursor denotes a snapshot position independently of page size. Real APIs may bind those values together. Never infer that compatibility without the service's documentation.

A snapshot change stops collection before publishing that page. A cursor cycle stops rather than looping forever. A page cap bounds even a nonrepeating cursor sequence. Corrupt or differently scoped saved state fails before network work. Local file errors propagate as file errors and are not retried as service failures.

## Share one budget across pages

The capstone calculates one collection deadline. Each page receives only the remaining time, including previous calls and waits. R03 remains the only retry owner for each request. The page collector controls traversal and persistence, not transient retries.

This course's completed snapshot can be read without a service request. That return is a local read. It does not re-check the caller's current permission or the source's current state. Start a new collection when either matters. To start a fresh collection, choose a new state path deliberately. Do not silently discard an incomplete checkpoint after a failure or reuse another principal's file.

## Check your reasoning

<details><summary>Why does a future hint that exceeds the remaining budget cause a stop?</summary><p>Calling earlier would ignore the service hint. Waiting would leave no time for another attempt. The caller receives a budget failure without another service call.</p></details>
<details><summary>Why publish records and cursor in one document?</summary><p>An interrupted update must not advance progress without its records or publish records with stale progress. One atomic replacement keeps both parts at the same committed page.</p></details>
<details><summary>What limits the resume guarantee?</summary><p>It relies on a stable service snapshot, valid cursor semantics, one writer and same-filesystem atomic replacement. Power-loss durability and coordinated writers need additional design.</p></details>

## References

The hint and quota material expands Day 4 of the [local integrations source](../../../../../crash_courses/resilient_integrations_crash_course.html). Pagination, scoped checkpoints, duplicate policy and the five-ticket snapshot are authored additions. See the [lab](../lab/README.md) for restart and fault experiments.

Primary references checked 8 December 2026: [Retry-After semantics](https://www.rfc-editor.org/rfc/rfc9110.html#section-10.2.3), [HTTP-date formats](https://www.rfc-editor.org/rfc/rfc9110.html#section-5.6.7), [429 Too Many Requests](https://www.rfc-editor.org/rfc/rfc6585.html#section-4) and [Python atomic replacement contract](https://docs.python.org/3.12/library/os.html#os.replace).
