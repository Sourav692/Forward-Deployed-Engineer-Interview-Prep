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
reading_time: "13 min"
source: "Resilient Integrations source; expanded course checkpoint"
author: Sourav Banerjee
last_updated: "22 December 2026"
tags: [HTTP, Python, reliability]
---

## A page retry can repeat already published work

Picture a collector that pulls support tickets from a service, one page at a time. It gets the first page with two tickets. Then it fails while fetching the next page.

Now you have two bad options. If you restart from the beginning, you repeat work you've already done. If you move your place forward before saving the records, you can lose data.

To avoid both, the collector needs a clear contract with the source. It also needs one **publication boundary**, a single step where the records and the progress marker get saved together.

A **cursor** tells the service where to pick up the collection next. Think of it as a bookmark the service hands you with each page. A **snapshot** names the fixed view of the source data that the whole collection reads from.

This course's made-up service returns both. Its cursor is opaque to the collector, which means your code stores it and passes it back without reading anything into it. The snapshot holds five starting tickets. New tickets written after that don't show up in the existing snapshot.

> **What you'll learn**
>
> - Read Retry-After values without going past the caller's time budget.
> - Explain how one client waiting differs from a shared quota scope and from coordinating many workers.
> - Save records and cursor together, then resume without publishing duplicates under the stated contract.

## Interpret hints inside the existing retry owner

Sometimes a service tells you how long to wait before you try again. A **Retry-After hint** is that message. It comes either as a number of seconds, like 2, or as an HTTP date that names a moment in time.

These two forms need different clocks. To turn a date into a delay, you need **wall-clock time**, the normal calendar time your computer shows. To track how much of the operation's time budget is used up, the code uses a **monotonic clock**, a clock that only ever moves forward. Keeping the two apart stops you from treating a calendar timestamp as if it were an amount of elapsed time.

The R04 adapter takes the parsed delay and hands it to the retry loop R03 already built. It doesn't add a second loop. R03's rules still apply. The request must still be safe to replay, and the attempt limit still counts. If a write doesn't support being repeated, the code stops before any hint gets a chance to allow a repeat.

Table 1 lays out this exercise's policy. For the date examples, pretend the wall clock reads the Unix epoch, the zero point of Unix time.

| Hint | What it means | What the code does |
| --- | --- | --- |
| Missing | The service gave no delay | Use the full jitter the retry loop already has |
| Unsigned integer 2 | Two seconds | Wait only if another call still fits in the budget |
| Date two seconds in the future | Two seconds, worked out from the wall clock | Same budget check |
| Date in the past | Zero seconds | The attempt limit still caps how often it repeats |
| Blank, negative, fractional or malformed | Not valid under this contract | Stop with a clear hint error |
| Two-second delay with one second left | A valid hint that can't fit | Stop without sleeping or calling again |

*Table 1: A valid service hint is still subordinate to safety and caller time.*

The parser puts a cap on very large number hints and rejects invalid values. It never retries earlier than a valid future hint says, even to squeeze one more call in before the deadline.

When the optional adapter is switched on and every attempt is used up, the code stops before it even works out a wait. When the adapter is off, the original R03 checkpoint keeps its explicit handoff behavior.

## Separate local waiting from shared quota coordination

A service usually limits how many requests it accepts. A **quota scope** says which callers share that limit. For example, every process using one credential or one service account might draw from the same quota.

Sleeping only slows down the client that sleeps. It delays that client's own next request. It can't coordinate the other processes using the same account. If three workers share one account and one of them waits, the other two keep sending.

The simulator sends remaining and reset headers. These are diagnostic fields that this particular service defines. They aren't a universal rate-limit standard, and they don't turn the client into a limiter for the whole fleet.

Now suppose several workers share one quota. A candidate could propose coordinated admission (a gate that decides which worker may send next), a shared queue or a token allocation policy. Any of these extensions needs its own rules for concurrency, fairness and restarts. This course builds one synchronous caller. It records the hints it sees and makes no claim about coordinating across workers.

## Publish one complete page transition

Figure 1 shows the publication boundary for a single writer. The records, the snapshot, the next cursor and whether the collection is complete all live together in one local JSON document.

```mermaid
flowchart LR
    F["Fetch current page"] --> V["Validate snapshot"]
    V --> M["Merge unique records"]
    M --> P["Write temporary state, then replace"]
    P --> F
```

*Figure 1: Resume state advances only with the records it describes.*

Before it sends any request, the collector loads the saved document, if there is one, and checks it. The document's scope has to match the service origin and the non-secret principal, meaning the identity the caller acts as.

Scope is configuration the caller supplies. Its job is to stop one caller's checkpoint from being picked up by another caller. Scope doesn't grant or deny access. The service still decides access on every request.

Every page that comes back has to carry the same snapshot. Records are matched by their identifier. If an exact duplicate arrives, the collector keeps one copy. If the same identifier comes back with different required content, that's a contract failure, and the collector stops instead of quietly overwriting the old record.

Once a page checks out, the collector writes a complete temporary document in the destination directory. It flushes that file and then atomically replaces the old one. **Atomic replacement** means the swap happens in one step. The saved file is either the old version or the new one, never a half-written mix.

Until the replace succeeds, the old saved state is the one that counts. This guarantee covers a process being interrupted, under a contract of one writer and a replace on the same filesystem. It doesn't promise to survive a power loss. It doesn't cover several writers, and it isn't a distributed transaction.

Saving records and progress in two separate files leaves a gap. An interruption between the two writes can save one without the other. For example, the cursor could move on to page three while the records from page two never land.

This exercise closes the gap by saving one document. A version backed by a database could use a transaction instead. It would need its own schema and concurrency contract.

## Trace interruption and resume

Table 2 follows the five-ticket fixture with a page size of two. A **fixture** is the fixed test data the simulator starts with. The collector treats every cursor value as a token that belongs to the service.

| Event | Saved records | Saved next cursor | What happens on resume |
| --- | --- | --- | --- |
| First page succeeds | Tickets 1 and 2 | Token for the second page | The first page is committed |
| Second fetch fails | Tickets 1 and 2 | Same token | Nothing moves forward halfway |
| New client resumes | Tickets 1 through 4 | Token for the third page | Picks up from the saved token |
| Final page succeeds | Tickets 1 through 5 | Null, complete | Later runs return the saved records |

*Table 2: A failed fetch leaves the last committed page available for restart.*

Walk through it row by row. After the first page, two tickets and the token for page two are saved together. The second fetch fails, and nothing saved changes. A brand-new client starts up, reads the saved token and fetches page two, which brings tickets 3 and 4. The last page brings ticket 5 and a null cursor, which marks the collection complete.

This simulator supports changing the page size from two to one. That works because its cursor points to a position in the snapshot, whatever the page size is. Real APIs may tie the cursor and the page size together. Never assume they're compatible unless the service's documentation says so.

The collector also stops on several other problems:

- A snapshot change stops collection before that page is saved.
- A **cursor cycle**, where the service hands back a cursor you've already seen, stops the run instead of looping forever.
- A page cap limits how many pages one run fetches, even when the cursors never repeat.
- Corrupt saved state, or state saved under a different scope, fails before any network call.
- Local file errors come back as file errors. They aren't retried as if the service had failed.

## Share one budget across pages

The capstone works out one deadline for the whole collection. Each page gets only the time that's left after earlier calls and waits. Say the collection has 10 seconds and the first two pages used 6. The third page then gets the remaining 4.

R03 stays the only retry owner for each request. The page collector handles moving through the pages and saving progress. It doesn't run its own retries for temporary failures.

Once a collection is complete, this course can return the finished snapshot without calling the service. That return is a local read. It doesn't re-check whether the caller still has permission, or what the source looks like now. If either of those matters, start a new collection.

To start fresh, pick a new state path on purpose. Don't quietly throw away an unfinished checkpoint after a failure, and don't reuse a file that belongs to another principal.

## Check your reasoning

<details><summary>Why does a future hint that exceeds the remaining budget cause a stop?</summary><p>Calling sooner would ignore what the service asked for. Waiting the full time would leave no room for another attempt. The caller gets a budget failure instead, and no extra call goes to the service.</p></details>
<details><summary>Why publish records and cursor in one document?</summary><p>If an update is interrupted, progress must never move ahead of its records, and records must never be saved with an out-of-date cursor. One atomic replace keeps both parts at the same committed page.</p></details>
<details><summary>What limits the resume guarantee?</summary><p>It depends on a stable snapshot from the service, a cursor that behaves as documented, one writer and an atomic replace on the same filesystem. Surviving a power loss or coordinating several writers needs more design.</p></details>

## References

The hint and quota material expands Day 4 of the [local integrations source](../../../../../crash_courses/resilient_integrations_crash_course.html). Pagination, scoped checkpoints, duplicate policy and the five-ticket snapshot are authored additions. See the [lab](../lab/README.md) for restart and fault experiments.

Primary references checked 8 December 2026: [Retry-After semantics](https://www.rfc-editor.org/rfc/rfc9110.html#section-10.2.3), [HTTP-date formats](https://www.rfc-editor.org/rfc/rfc9110.html#section-5.6.7), [429 Too Many Requests](https://www.rfc-editor.org/rfc/rfc6585.html#section-4) and [Python atomic replacement contract](https://docs.python.org/3.12/library/os.html#os.replace).
