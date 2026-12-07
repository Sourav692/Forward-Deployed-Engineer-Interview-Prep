---
title: "Migrating live data"
subtitle: "Copy data that keeps changing with change capture, prove the copy with reconciliation that goes past row counts, and test the new system with shadow traffic and parallel runs that do not repeat real-world actions."
track: "Deploying and Operating in the Customer's Estate"
module_group: Release and operate
module_code: T23.4
module_name: Releases, cutover and recovery
lesson: 3
lessons: ["Builds you can reproduce and promote", "Safe rollouts", "Migrating live data", "Cutover and rollback decisions", "Backups, RTO, RPO and restore drills", "Practise releases and cutover"]
level: intermediate
reading_time: "13 min"
source: "Forward Deployed Engineering track"
author: Sourav Banerjee
last_updated: "20 November 2026"
tags: [data migration, change data capture, reconciliation, shadow traffic, parallel runs]
---

## Start with the parallel run that did the work twice

Thornbury ran both booking systems live during a comparison and duplicated collection requests and emails. Keep one system authoritative for external effects during parallel validation.

> **What you'll learn**
>
> - Copy a live database with a bulk load and change data capture.
> - Reconcile with checksums and business totals, not only row counts.
> - Use shadow traffic to compare behaviour without effects.
> - Run two systems in parallel with one allowed to act.

## Copying data that keeps changing

Bulk copy a stable snapshot and then replay changes past its watermark. Catch up to an agreed lag, reconcile values and versions, then transfer write ownership. Keep shadow traffic from emitting real side effects.

```mermaid
flowchart LR
  S["Old booking database"] -->|"bulk copy at log position P"| T["New booking database"]
  S -->|"transaction log from P"| C["Change capture"]
  C --> Q["Event stream"]
  Q --> A["Apply: transform and upsert"]
  A --> T
  S --> R["Reconciliation job"]
  T --> R
```

*Figure 1: The bulk copy and the change stream start at the same log position, so no change falls between them. Reconciliation reads both sides.*

**Related lessons.** [Recoverable data syncs](../../../start-here/engineering-foundations/distributed-systems-essentials/recoverable-data-syncs.md), [backfills while live](../../fde-building-in-the-estate/customer-data-pipelines/backfills-while-live.md).

## Reconciliation beyond row counts

Reconcile Thornbury's 1,204,310 bookings in layers. Start with counts by partition, compare checksums of stable fields, then verify business invariants and a sample of real bookings. Resolve discrepancies before moving write ownership.

<div class="learning-widget evidence-switcher" id="reconcile-switcher">
<p class="widget-intro">The same migrated copy of 1,204,310 bookings, checked three ways. Each check reads both databases.</p>
<div class="mode-controls" hidden role="group" aria-label="Reconciliation check">
<button type="button" data-mode="counts" aria-pressed="false" aria-controls="counts-result">Row counts</button>
<button type="button" data-mode="checksums" aria-pressed="false" aria-controls="checksums-result">Field checksums</button>
<button type="button" data-mode="totals" aria-pressed="false" aria-controls="totals-result">Business totals</button>
</div>
<section id="counts-result" class="mode-panel" data-announcement="Row counts selected. Counts match, nothing found."><h4>Row counts</h4><ul><li>Old: 1,204,310 bookings. New: 1,204,310 bookings.</li><li>Counts per depot and per month also match.</li><li>Finds lost or duplicated rows. Says nothing about their contents.</li></ul><p>Result: pass. Both faults below are invisible.</p></section>
<section id="checksums-result" class="mode-panel" data-announcement="Field checksums selected. 2,180 rows with shifted dates found."><h4>Field checksums</h4><ul><li>Hash the compared fields of each row, with source values passed through the mapping rules, and compare hashes per day of collection.</li><li>Three days mismatch. Drilling into them finds 2,180 bookings whose collection date moved by one day.</li><li>Cause: the transform converted local times near midnight to UTC and kept only the date.</li></ul><p>Result: a field-level fault in rows that counted correctly.</p></section>
<section id="totals-result" class="mode-panel" data-announcement="Business totals selected. 57 open bookings missing from the new system's workload."><h4>Business totals</h4><ul><li>Compare what the business runs on: open collections per depot for the next seven days, and chargeable weight per customer per month.</li><li>Old: 8,412 open collections. New: 8,355.</li><li>The 57 missing are bookings on hold, which the mapping turned into cancelled. Their fields matched the transform's rule exactly.</li></ul><p>Result: a mapping fault that checksums cannot see, because both sides agreed with a wrong rule.</p></section>
<p class="switch-status" aria-live="polite"></p>
</div>

## Shadow traffic

**Shadow traffic** copies real requests to the new system, compares its responses with the old system's, and throws the new responses away. Users see only the old system. Martin Fowler calls the related practice of running new code on real traffic without exposing it a dark launch.

Shadowing is safe for reads by default. Writes need care:

- **Point the shadow at its own data,** a copy kept current by change capture, so shadow writes never touch the system of record.
- **Disable or record every outbound effect.** The shadow's email, haulier and payment adapters write to a log of intended actions, which you compare with the old system's actual ones.
- **Compare meaning, not bytes.** Responses differ in timestamps, generated IDs and field order. Normalise those, then diff.
- **Watch load.** Shadow traffic doubles the requests some dependencies receive. Sample, for example one request in ten, if a shared dependency cannot take the extra load.

## Parallel runs with one system allowed to act

- A **parallel run** puts both systems through the same real workload over days, often including month-end or other periodic jobs, and compares outcomes. It is the strongest test before cutover and the one that caused Thornbury's double collections.
- The rule that would have prevented them: exactly one system is the **system of record** and the only one allowed to act on the outside world. The other runs in compare mode.

| Side effect | In the system of record | In the system under test |
| --- | --- | --- |
| Haulier collection requests | Sent | Written to an intended-actions log |
| Customer emails | Sent | Rendered and stored, not sent |
| Payments and invoices | Taken and issued | Calculated and compared |
| Calls to partner APIs that change state | Made | Pointed at a sandbox or a recorder |
| Data written to shared stores | Written | Written to its own copy |

*Table 1: Who may act during a parallel run. The system under test proves what it would have done, without doing it.*

- Compare the intended-actions log with what the old system did each day: same collections, same amounts, same recipients. Also give every action an **idempotency key** derived from the booking, such as the booking ID plus the action type, and have the haulier integration reject a repeat, as [idempotent writes](../../../start-here/engineering-foundations/apis-and-backend/idempotent-writes-and-long-running-jobs.md) describes. That second layer turns any slip in the first rule into a rejected duplicate instead of a lorry.

- Thornbury restarted its parallel run a fortnight later with the new system in compare mode.
- Over seven days the intended-actions log matched the old system's actions for all but 14 collections, each traced to a known rounding rule.

## Limits of this lesson

- **Change capture needs access.** Reading the transaction log needs database settings and grants the customer's database team must approve.
- **Some systems cannot be shadowed.** Mainframe batch jobs and vendor products may offer no way to copy traffic. Parallel runs on batch outputs may be the only option.
- **Composite engagement.** Thornbury Freight, Bisi, the parallel run and its figures are illustrative, not a real customer.

## Interview angle

Each answer is an outline to say in about two minutes. Open each question and try it aloud before reading.

<details>
<summary>Interview question 1. Explain how you would move a customer's live database to a new system, and how you would prove the move was correct before switching users over.</summary>

- **Answer:** Bulk-copy the data as of a log position and stream changes from that same position with change capture, applying them idempotently, including deletes. Reconcile in layers: row counts, per-partition checksums of the fields, then business totals the customer's staff choose. Shadow real requests to compare responses without effects. If risk justifies it, run both systems in parallel over a full business cycle, with only the old one allowed to act and the new one logging intended actions for comparison.
- **Trade-off:** Each layer adds days. Skipping layers moves the discovery to after cutover.
- **Follow-up to expect:** "How do you know when to stop?" Agreed thresholds for each check, signed by the business owner.

</details>

## References

1. Debezium, [Debezium documentation](https://debezium.io/documentation/reference/stable/index.html), accessed 17 November 2026. Change data capture from database transaction logs, including snapshots and delete events.
2. PostgreSQL, [Logical replication](https://www.postgresql.org/docs/current/logical-replication.html), accessed 17 November 2026. Initial data copy followed by streamed changes from the write-ahead log.
3. Martin Fowler, [Dark Launching](https://martinfowler.com/bliki/DarkLaunching.html), accessed 17 November 2026. Running new behaviour on real traffic without exposing it to users.
4. Martin Fowler, [Strangler Fig Application](https://martinfowler.com/bliki/StranglerFigApplication.html), accessed 17 November 2026. Replacing a legacy system gradually instead of in one switch.

## Key takeaways

- Start the bulk copy and change capture at one log position, and apply changes idempotently, deletes included.
- Row counts catch lost rows. Checksums catch wrong fields. Business totals catch wrong rules.
- Shadow traffic compares behaviour with no effects, if outbound adapters are disabled.
- In a parallel run, one system acts and the other logs what it would have done.
- Idempotency keys turn a slip into a rejected duplicate.

## Check yourself

<details>
<summary>1. Why did the business totals catch the 57 bookings when checksums did not?</summary>

The transform mapped "on hold" to "cancelled" every time. Checksums passed source values through the same mapping rules, so both sides agreed. Only a business figure showed the rule was wrong.

</details>

<details>
<summary>2. What decides the length of the write freeze at cutover in a change-capture migration?</summary>

The change-capture lag. Writes stop on the old system, and you wait until every committed change has reached the target and reconciliation passes.

</details>

<details>
<summary>3. Why is an idempotency key worth adding even when the system under test has its outbound adapters disabled?</summary>

Configuration mistakes happen. If one adapter is left live, the receiving system rejects the repeated action instead of carrying it out twice.

</details>
