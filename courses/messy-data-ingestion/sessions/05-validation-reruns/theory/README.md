---
title: "Reconcile every known record and publish complete runs"
subtitle: "Keep record outcomes disjoint and expose interruption before a consumer sees a new snapshot."
track: Engineering crash courses
module_group: Messy Data Ingestion
module_code: I05
module_name: Reconcile every known record and publish complete runs
lesson: 1
lessons: ["Reconcile every known record and publish complete runs"]
level: intermediate
reading_time: "10 min"
source: "Messy Data Ingestion source, expanded course checkpoint"
author: Sourav Banerjee
last_updated: "8 December 2026"
tags: [Python, ingestion, provenance]
---

## Adding updated to accepted can double-count a run

A summary reports ten accepted records and two updated records. If the updates are already included in accepted, adding both can invent two extra inputs. Counts need definitions before they can detect loss.

A **record outcome** assigns one terminal category to each known input record. A **run snapshot** groups all document, duplicate, quarantine and summary files that belong together. This course separates record accounting from file failures and publishes one complete snapshot through a pointer.

> **What you'll learn**
>
> - Reconcile new, updated, unchanged, duplicate and quarantined outcomes.
> - Retain reasons, lineage, source locations, pipeline version and processing time.
> - Rerun unchanged inputs and inject publication failure without exposing false success.

## Define disjoint outcomes against a prior snapshot

A canonical distinct revision is new when its document identity did not occur in the previous published snapshot. It is updated when that business identity existed but this revision did not. It is unchanged when the same scoped identity/revision pair already existed. Two different revisions first seen together can both be new relative to an empty prior snapshot. This policy retains history and does not select a newest revision by hash order.

An exact duplicate receipt within the current batch maps to one canonical revision. A quarantined record retains its reasons. Each known record appears once in the outcome ledger. Accepted is a subtotal of new, updated and unchanged, not an additional disjoint category.

Table 1 follows the actual core fixture reference run.

| Category | Count | Interpretation |
| --- | --- | --- |
| New accepted revisions | 9 | No prior snapshot |
| Updated / unchanged | 0 / 0 | No earlier published comparison |
| Duplicate receipts | 1 | Mapped to a canonical revision |
| Quarantined known records | 12 | Parse or validation reasons retained |
| Known records read | 22 | 9 + 0 + 0 + 1 + 12 |
| Blank physical lines | 2 | Separate from record totals |
| Failed files/remainders | 3 | Unknown missing record counts are not invented |

*Table 1: Record reconciliation describes observed trustworthy boundaries, while file failures remain visible separately.*

An unchanged rerun against that published snapshot has nine unchanged accepted revisions, one duplicate and twelve quarantines. A later ingestion time does not alter identity. A changed body for a known business document becomes updated. Output retains each observed distinct revision under the I04 history policy.

## Retain evidence without changing raw inputs

Quarantine records carry filename, logical record, physical line, issue list, pipeline version, ingestion time and the available input/excerpt. Duplicate mappings retain original receipt metadata and canonical destinations. Accepted documents retain source timestamps and physical location metadata in addition to their source URI.

File failures record their known position and number of earlier observed records where available. The damaged CSV contributes two known valid records and a failed unknown remainder. It does not contribute an invented third rejected row. Counts of reasons can exceed counts of quarantined records because one record may violate several requirements.

The raw export remains immutable. Correct mappings or source-owned replacement files rather than editing the original to make a test pass. Quarantine and duplicate metadata may contain source-sensitive content in real work. Storage and access controls would need to follow the source policy.

## Understand partial multi-file publication

Writing documents, then chunks, then a summary directly into a public output directory creates an interruption gap. A consumer might read new documents with old chunks or a missing summary. Figure 1 shows that partial exposure.

```mermaid
flowchart LR
    D["Write documents"] --> C["Write chunks"]
    C --> X["Interrupted summary"]
```

*Figure 1: Independent public file writes can expose a mixture of run states.*

The reference instead creates a private staging directory with an INCOMPLETE marker. It writes all outputs, flushes files, finishes a COMPLETE marker and moves the directory to its final run name. A same-directory atomic pointer replacement publishes that name last. Figure 2 separates preparation from the commit point.

```mermaid
flowchart LR
    S["Stage run files"] --> V["Complete snapshot"]
    V --> P["Replace CURRENT pointer"]
    P --> R["Consumer reads run"]
```

*Figure 2: CURRENT advances only after the complete run files exist.*

Consumers follow CURRENT and its COMPLETE run. They do not enumerate staging directories as successful runs. Failure during output leaves a visible incomplete stage and the old pointer unchanged. Failure to replace the pointer can leave an unreferenced complete run, which is safe to inspect without publishing it automatically. Corrupt pointers fail instead of silently resetting prior state.

This is a single-writer, local process-interruption contract. File flushing and atomic replacement do not establish full directory power-loss durability, concurrent-writer coordination or distributed transactions. Those need additional storage rules and tests.

## Diagnose failure and rerun deliberately

Inject a failure after two output files. Confirm that the prior CURRENT bytes are unchanged and the incomplete stage remains visible. Rerun from the immutable source set after resolving the cause. Verify both stable document/chunk identity and changed operational time.

A completed run can still have quarantines or file failures. Its summary must distinguish completed processing from clean data. The CLI later returns a distinct partial-data status rather than claiming that every source record was read. The unknown remainder remains part of the operational follow-up.

## Check your reasoning

<details><summary>Why is accepted excluded from the disjoint sum?</summary><p>Accepted already equals new plus updated plus unchanged. Adding it again would double-count those same records.</p></details>
<details><summary>What can change between two otherwise identical reruns?</summary><p>Operational ingestion time and run location may change. Stable source identities, revision/content fingerprints and chunk IDs must remain stable under the same policy.</p></details>
<details><summary>What is the publication commit point?</summary><p>The atomic CURRENT pointer replacement. All referenced run files must be complete first. Staging or unpointed directories are not published snapshots.</p></details>

## References

Expanded from Day 5, its count/reason requirements and the review checklist in the [local ingestion source](../../../../../crash_courses/messy_data_ingestion_crash_course.html). Disjoint prior-snapshot outcomes, marker/pointer publication and injected failures are authored additions. The [lab](../lab/README.md) supplies commands and independent checks.

Primary reference checked 8 December 2026: [Python file replacement](https://docs.python.org/3.12/library/os.html#os.replace). The guarantee here is explicitly narrower than durable distributed publication.
