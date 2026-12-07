---
title: "Incremental loads and watermarks"
subtitle: "Track what changed with timestamps, increasing IDs or change capture, handle tied timestamps and late commits, and survive a crash between the write and the checkpoint."
track: "Building Inside the Customer's Estate"
module_group: Software and data
module_code: T21.2
module_name: "Data pipelines in the customer's estate"
lesson: 2
lessons: ["ETL, ELT, batch or stream", "Incremental loads and watermarks", "Duplicates and entity resolution", "Schema drift and late data", "Backfills while live", "Practise customer data pipelines"]
level: intermediate
reading_time: "15 min"
source: "Forward Deployed Engineering track"
author: Sourav Banerjee
last_updated: "20 November 2026"
tags: [data pipelines, incremental loads, watermarks, change data capture, checkpoints]
---

## Start with the orders that never arrived

Lowther read orders with an update timestamp later than the last recorded value. That can miss rows with tied timestamps or late commits. Persist a cursor only after a successful, replay-safe write.

> **What you'll learn**
>
> - Choose between timestamps, increasing IDs and change data capture.
> - Handle tied timestamps and late commits without losing rows.
> - Order the write and the checkpoint so a crash between them is harmless.
> - Name what incremental tracking cannot see, and how to catch it.

## Three ways to know what changed

Use source change capture when available, otherwise a composite watermark or a reconciled snapshot diff. Handle deletes explicitly. For timestamp polling, use a tie-break key and account for changes committed after the poll.

| Method | How it works | Sees updates? | Sees deletes? | Main risk |
| --- | --- | --- | --- | --- |
| Timestamp column | Read rows with `updated_at` after the watermark | Yes, if every write sets it | No | Ties, late commits, writes that skip the column |
| Increasing ID | Read rows with an ID above the last one seen | No | No | IDs committed out of order |
| Change data capture (CDC) | Read the database's own change log | Yes | Yes | Needs access and approval from the database owner |

*Table 1: Three ways to track change. Each answers "what changed?" with different blind spots.*

## Ties and late commits

- **Ties.** If a page records 120 of 300 rows at the same timestamp, a strictly greater timestamp query misses 180. Order and checkpoint by timestamp plus stable row ID.
- **Late commits.** A transaction may commit after you pass its timestamp. Use commit-ordered change capture where possible, or an overlapping lookback and idempotent upsert. Reconcile for changes outside the lookback.

```mermaid
sequenceDiagram
  participant B as Batch job
  participant DB as Order database
  participant S as Sync
  B->>DB: 10:00:04 start, stamp 1,200 rows 10:00:04
  S->>DB: 10:00:06 read rows after 09:45:02
  DB-->>S: rows up to 10:00:05 (batch not yet visible)
  S->>S: save watermark 10:00:05
  B->>DB: 10:00:09 commit
  S->>DB: 10:15:06 read rows after 10:00:05
  DB-->>S: batch rows stamped 10:00:04 are behind the watermark
```

*Figure 1: A late commit. The rows become visible after the watermark has passed their timestamp.*

## Write, then checkpoint

The watermark is saved as a **checkpoint**: the point the next run starts from. The order of the write and the checkpoint decides what a crash does.

- **Checkpoint first, then write.** A crash after the checkpoint loses the batch. The next run starts after it.
- **Write first, then checkpoint.** A crash after the write repeats the batch. The next run starts from the old checkpoint.

Repeating is recoverable. Losing is not. So write first, and make the write idempotent so a repeat is harmless. Where the target is a database, a stronger option writes the rows and the checkpoint in one transaction, so both happen or neither does.

The walkthrough follows one Lowther run that crashes in the gap.

<div class="walkthrough learning-widget" id="checkpoint-walkthrough">
<p class="widget-intro">One sync run reads 4,000 changed orders. The process is killed after the write and before the checkpoint is saved.</p>
<div class="step-controls" hidden role="group" aria-label="Crash between write and checkpoint"><button type="button" data-step="0" aria-pressed="false" aria-controls="ckpt-step-0">1. Read</button><button type="button" data-step="1" aria-pressed="false" aria-controls="ckpt-step-1">2. Write</button><button type="button" data-step="2" aria-pressed="false" aria-controls="ckpt-step-2">3. Crash</button><button type="button" data-step="3" aria-pressed="false" aria-controls="ckpt-step-3">4. Rerun</button></div>
<div class="step-panels"><section id="ckpt-step-0" class="step-panel" aria-labelledby="ckpt-heading-0"><h4 id="ckpt-heading-0">1. Read from the checkpoint</h4><dl><dt>State</dt><dd>Checkpoint holds 10:00:05 and order 88,412.</dd><dt>Action</dt><dd>Read rows after that pair, minus the 10-minute lookback: 4,000 rows.</dd></dl></section><section id="ckpt-step-1" class="step-panel" aria-labelledby="ckpt-heading-1"><h4 id="ckpt-heading-1">2. Write with an upsert</h4><dl><dt>State</dt><dd>Target now holds the 4,000 orders at their latest values.</dd><dt>Action</dt><dd>Each row is inserted or replaced by order ID.</dd></dl></section><section id="ckpt-step-2" class="step-panel" aria-labelledby="ckpt-heading-2"><h4 id="ckpt-heading-2">3. Crash before the checkpoint</h4><dl><dt>State</dt><dd>Target is updated. Checkpoint still holds 10:00:05 and order 88,412.</dd><dt>Risk</dt><dd>If the write had been a plain insert, the next run would double these orders.</dd></dl></section><section id="ckpt-step-3" class="step-panel" aria-labelledby="ckpt-heading-3"><h4 id="ckpt-heading-3">4. Rerun from the old checkpoint</h4><dl><dt>State</dt><dd>The same 4,000 rows are read again, plus anything new.</dd><dt>Result</dt><dd>The upsert replaces each order with the same values. Totals are unchanged, and the checkpoint now advances.</dd></dl></section></div>
<div class="step-footer" hidden><button type="button" data-walk="previous">Previous</button><p class="step-status" aria-live="polite"></p><button type="button" data-walk="next">Next step</button></div>
</div>

- The walkthrough is a scripted illustration. Checkpoint storage, replay and reconciliation are taught in [recoverable data syncs](../../../start-here/engineering-foundations/distributed-systems-essentials/recoverable-data-syncs.md), which feeds incremental reads, events and reconciliation into one idempotent processor, and idempotent writes in [durability and idempotency](../../../production-ai-engineering/production-ai/agentic-workflow-platforms/durability-and-idempotency.md).

## What incremental tracking cannot see

A watermark only sees rows whose tracking column moved. It misses:

- **Hard deletes.** A deleted row has no timestamp to read. Ask for soft deletes, a deletes table or CDC.
- **Writes that skip the column.** A support engineer runs a bulk SQL fix and forgets `updated_at`. A database trigger that sets the column on every update closes this gap.
- **Clock changes.** If the application sets timestamps from several servers, their clocks disagree. Use the database clock.
- **Reset or recycled IDs.** A restore or migration can restart a sequence below your watermark.

None of these raise an error. Catch them with a regular **reconciliation**: compare row counts and a checksum of key fields per day between source and target, and alert on a mismatch. Lowther's weekly comparison was what found the skipped rows. Run it daily, and run a full reload of a recent window when it fails.

## Limits of this lesson

- **Database details vary.** Timestamp precision, transaction behaviour and CDC options differ by engine. Check the customer's version.
- **Lookback is a guess.** It covers transactions up to its length. A longer one still slips through, which reconciliation must catch.
- **Composite engagement.** Lowther Grocers, its staff and its figures are illustrative, not a real customer.

## Interview angle

Each answer is an outline to say in about two minutes. Open each question and try it aloud before reading.

<details>
<summary>Interview question 1. How do you track progress in an incremental load, and where does that tracking break?</summary>

- **Answer:** Keep a checkpoint of the last position read: a timestamp, an increasing ID, or a position in the change log. Timestamps miss ties at page boundaries, late commits and writes that skip the column. IDs miss updates and out-of-order commits. Neither sees hard deletes. I use a composite cursor of timestamp and key, a lookback window, upserts so re-reads are harmless, and a daily reconciliation of counts and checksums.
- **Trade-off:** CDC sees everything in commit order but needs the database owner's approval and more operation.
- **Follow-up to expect:** "How long is the lookback?" Longer than the longest transaction, which you ask the database team for.

</details>

<details>
<summary>Interview question 2. Your job writes a batch to the target, then crashes before saving its checkpoint. What happens next, and how do you design for it?</summary>

- **Answer:** The next run starts from the old checkpoint and reads the same batch again. With plain inserts, that doubles the rows. So write first, checkpoint second, and make the write idempotent: upsert by primary key, or replace a whole partition. If the target is a database, write the rows and the checkpoint in one transaction. Never checkpoint first, because a crash then loses the batch silently.
- **Trade-off:** Upserts cost more than appends. Appends are faster but need deduplication downstream.
- **Follow-up to expect:** "The target only supports appends." Add a batch ID and deduplicate on read, keeping one copy per key.

</details>

## References

1. PostgreSQL, [Logical decoding](https://www.postgresql.org/docs/current/logicaldecoding.html), accessed 17 November 2026. Streaming committed changes from the write-ahead log.
2. Debezium, [Debezium documentation](https://debezium.io/documentation/reference/stable/), accessed 17 November 2026. Change data capture from database logs, including deletes.
3. PostgreSQL, [Transaction isolation](https://www.postgresql.org/docs/current/transaction-iso.html), accessed 17 November 2026. When a transaction's changes become visible to other readers.
4. The author's own field experience, the basis for the Lowther failure and the reconciliation habit.

## Key takeaways

- Timestamps, increasing IDs and change capture each have blind spots. Know them before you choose.
- Use a composite cursor of timestamp and key so ties at a page boundary are not skipped.
- Add a lookback window for late commits, and upsert so re-reads change nothing.
- Write first, checkpoint second, and make the write idempotent.
- Reconcile counts and checksums daily to catch deletes and silent misses.

## Check yourself

<details>
<summary>1. Why did Lowther's watermark skip 1,200 orders without any error?</summary>

The rows were stamped 10:00:04 but became visible at 10:00:09, after the sync had moved its watermark to 10:00:05.

</details>

<details>
<summary>2. Why is writing before checkpointing safer than the reverse?</summary>

A crash after the write repeats the batch, which an idempotent write absorbs. A crash after the checkpoint skips the batch, and nothing reads it again.

</details>

<details>
<summary>3. Which change does a timestamp watermark never see?</summary>

A hard delete, because the deleted row has no timestamp left to read.

</details>
