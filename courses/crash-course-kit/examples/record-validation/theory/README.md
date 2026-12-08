---
title: "Validate a record before counting it"
subtitle: "Make acceptance and rejection visible before exporting data."
track: Engineering crash courses
module_group: Course setup
module_code: Example
module_name: Record validation
lesson: 1
lessons: ["Validate a record before counting it"]
level: beginner
reading_time: "5 min"
source: "Local ingestion outline, expanded into a small validation example"
author: Sourav Banerjee
last_updated: "8 December 2026"
tags: [validation, ingestion, reconciliation]
---

## A successful run can hide missing records

A ticket export contains five records. Two contain useful text. The other three contain blank text, a number where text belongs, or an array where a ticket object belongs. An importer that writes two records and reports success leaves the operator unable to distinguish rejected input from accidental loss.

This fictional fixture illustrates **record validation**, the decision that an input meets a declared contract. The contract for this exercise accepts an object whose text field is a string containing a non-whitespace character. Every other input receives a rejection reason. This small contract teaches the execution workflow before later lessons add identity, dates, and access controls.

> **What you'll learn**
>
> - Trace a record through shape and text checks.
> - Account for accepted and rejected records separately.
> - Explain what a passing validation check does not establish.

## Give each record one outcome

An **accepted record** meets the exercise's input contract. A **quarantined record** fails that contract and remains available for investigation with its rejection reason. Neither outcome modifies the original record.

Figure 1 groups the ordered checks inside one validation boundary. Shape comes first because inspecting a named field assumes an object. Text type comes next because a number cannot satisfy a string contract. Whitespace is checked only after text has the expected type.

```mermaid
flowchart LR
    A["Input record"] --> B["Check shape and text"]
    B -->|Valid| E["Accept unchanged"]
    B -->|Invalid| Q["Quarantine with reason"]
```

*Figure 1: One record reaches exactly one terminal outcome under the exercise contract.*

An unexpected array reaches quarantine at the first decision. Blank string text passes the shape and type checks but fails the content check. Useful text reaches acceptance. A rejection reason identifies the failed contract, which lets an operator distinguish malformed exports from content that needs a different policy.

## Reconcile the fixture

**Reconciliation** compares input counts with the counts assigned to terminal outcomes. For this exercise, the rule is input records equal accepted records plus quarantined records. These categories are mutually exclusive: a record cannot contribute to both counts.

Table 1 traces the fictional fixture. The notebook and terminal checks use the same fixture and selected Python implementation.

| Input | Decision | Outcome |
|---|---|---|
| Object with a login issue | Nonempty string text | Accepted |
| Object with whitespace text | No non-whitespace character | Quarantined |
| Object with numeric text | Text has the wrong type | Quarantined |
| Array of values | Record has the wrong shape | Quarantined |
| Object with an export result | Nonempty string text | Accepted |

*Table 1: The five inputs produce two accepted and three quarantined outcomes.*

The total reconciles because all five inputs appear in exactly one outcome. In a later deduplication lesson, duplicates need their own explicit treatment. Adding an updated counter also requires defining whether updates are a subset of accepted records or a separate terminal outcome.

## Diagnose a missing outcome

The **silent-drop failure** occurs when invalid input disappears without an outcome or reason. Suppose the array triggers an unexpected exception and the caller continues without counting it. The written output still contains two useful records, but two accepted plus two quarantined accounts for only four inputs.

The guard is an explicit outcome for each input and a reconciliation assertion. Repairing the exception alone does not establish the accounting invariant. A regression check must show that the previously lost input now appears in quarantine with a reason.

This fixture is a decoded list with a known length. An unreadable file may have an unknown record count. A complete ingestion system must report file errors separately rather than inventing a count. Blank physical lines in a line-based file also need an explicit policy before they can be treated as records or ignored lines.

## State the contract's limits

Accepted text can still be inaccurate, sensitive, duplicated, or inaccessible to the eventual caller. This exercise validates only shape and usable text. The later course must define identity, revision, timestamps, source location, and access scope before publishing records or chunks.

The reference function leaves input objects unchanged. That makes before-and-after inspection possible, but it does not create a durable quarantine store or an atomic output transaction. Those guarantees require additional pipeline behavior and failure tests.

## Check your reasoning

<details><summary>Why check object shape before inspecting text?</summary><p>The text-field operation assumes an object with named fields. An array or null input must receive its own rejection before that assumption is used.</p></details>

<details><summary>Two accepted and two quarantined records remain from five inputs. What should happen?</summary><p>The run must expose the discrepancy. Locate the missing input, assign an explicit outcome, and add a regression check before reporting successful reconciliation.</p></details>

<details><summary>Does acceptance establish that the record is safe to publish?</summary><p>No. This contract checks shape and text only. Access policy, provenance, identity, and other course requirements remain separate checks.</p></details>

## References

The [Messy Data Ingestion source outline](../../../../../crash_courses/messy_data_ingestion_crash_course.html) supplies the validation, quarantine, immutable-input, and reconciled-count requirements. The fictional fixture, explicit shape/type rules, and silent-drop trace are additions for this setup example. This page adapts that narrow requirement, not the complete six-day course.
