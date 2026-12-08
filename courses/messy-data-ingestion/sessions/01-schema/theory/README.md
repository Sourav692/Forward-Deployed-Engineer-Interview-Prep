---
title: "Define the source contract before transforming data"
subtitle: "Record identity, field meaning and access decisions before cleaning the first export."
track: Engineering crash courses
module_group: Messy Data Ingestion
module_code: I01
module_name: Define the source contract before transforming data
lesson: 1
lessons: ["Define the source contract before transforming data"]
level: intermediate
reading_time: "10 min"
source: "Messy Data Ingestion source, expanded course checkpoint"
author: Sourav Banerjee
last_updated: "8 December 2026"
tags: [Python, ingestion, provenance]
---

## Identical text can belong to different customers

Two ticket exports contain the same troubleshooting paragraph. One belongs to tenant alpha and another to tenant beta. Removing one because the text matches can erase a business record and cross an access boundary. Before cleaning the files, establish what a document represents and who may read it.

A **source contract** states how an export maps to canonical fields, which values are required, and which ambiguities must stop automatic processing. A **canonical schema** gives different source formats one shared set of meanings. Parsing extracts values. Normalisation makes declared representations consistent. Validation decides whether the result satisfies the contract. Deduplication compares valid identities and revisions.

> **What you'll learn**
>
> - Profile source encodings, fields and failures without guessing their meaning.
> - Map two source systems into the complete canonical dictionary.
> - Define missing-ID, timestamp, unknown-field and access policies before transformation.

The course uses fictional support tickets, knowledge articles and a Markdown runbook. No private customer export is required. Session allocations and reading times are estimates until a learner records actual study time.

## Profile observations separately from decisions

**Profiling** records what files contain: formats, field names, types, absent values, aliases, encodings and failures. A sample containing a string ACL does not prove that every string should become an access list. A source owner must explain its encoding and permission meaning.

Figure 1 separates observed evidence from the approved policy used by the pipeline.

```mermaid
flowchart LR
    F["Fictional exports"] --> P["Profile evidence"]
    P --> C["Approve source contract"]
    C --> T["Transform and validate"]
```

*Figure 1: Transformation follows explicit decisions rather than inferring permissions from examples.*

The shared corpus has eight files. It includes a quoted multiline CSV field, damaged quoting, invalid UTF-8, malformed JSON, renamed fields and a changed ACL type. Inspect sensitive fields, optionality, missing identifiers, timestamp examples and repeated exports. A profiler reports those observations while preserving raw inputs.

The supplied profiling harness reuses a reviewed parser so this session can examine evidence before the independent reader exercise. Implementing that reader remains I02's task. An observed type is evidence about the fixture, not a universal service guarantee.

## Define all canonical fields

Table 1 preserves the source's twelve canonical fields and adds two explicit course fields. The earlier planning inventory incorrectly counted thirteen source fields. The source itself lists twelve.

| Field | Meaning and policy |
| --- | --- |
| doc_id | Scoped business identity or a declared deterministic fallback |
| source_system | Namespace that interprets the source identifier |
| source_record_id | Durable source identifier, nullable only where the contract permits fallback |
| title | Normalised source title |
| text | Document body with meaningful structure preserved |
| created_at | Source creation time in UTC, or an explicit missing value |
| updated_at | Source update time in UTC, or an explicit missing value |
| record_type | Declared type such as ticket, article, policy or runbook |
| acl | Explicit nonempty list of permitted principals |
| source_uri | Source file and logical record provenance |
| content_hash | SHA-256 fingerprint of normalised body text |
| ingested_at | Operational processing time, excluded from content identity |
| tenant | Course addition that separates access boundaries |
| revision_id | Course addition that identifies a retained document revision |

*Table 1: Source meaning, derived identity and operational time have different roles.*

An **access control list**, or ACL, names who may access a record. This course rejects missing or empty access scope. It defines no implicit public-data policy. A runbook can receive a scope default only because its source contract explicitly declares that fictional ownership. Never infer public access from an empty field.

I04 retains each distinct content revision and separate duplicate receipts. This is history retention, not latest-version selection. A content fallback cannot link two changed exports as revisions of one business item without an additional stable identifier.

## Map fields and resolve ambiguity explicitly

Table 2 compares two actual source contracts. Unknown fields are quarantined unless they appear in the contract's explicit ignored-field list.

| Canonical meaning | Helpdesk CSV | Knowledge JSONL |
| --- | --- | --- |
| Source ID | ticket_id, required | id, required |
| Title | subject | title |
| Body | description | body or description, conflict rejected |
| Update time | modified, naive values use Asia/Kolkata | updated, an explicit offset is required |
| ACL | Declared separator in a string | A list, with no automatic string conversion |
| Type | ticket | article or policy |

*Table 2: A shared schema does not erase source-specific formats or safety decisions.*

A **field alias** is a documented alternate name for the same meaning. If body and description both exist with different values, choosing one silently would hide a conflict. A renamed body_text field remains unknown until the owner approves a mapping change. An incompatible type must also be handled explicitly.

Missing timestamps remain null only when the field is optional. Required update times are quarantined when absent or ambiguous. Source timestamps and ingestion time remain distinct. A new processing time must not invent a new content revision.

## Review the contract before accepting it

The independent task produces a data dictionary, profiling evidence and a source mapping. Its review function flags missing content/scope mappings, ambiguous aliases, undeclared missing-ID/unknown-field policy and unknown source names. A clean review result certifies only the implemented checks. It cannot prove that a fictional or real source owner intended the chosen permissions.

For a new source, retain open questions instead of assigning arbitrary defaults. Explain one accepted record, one quarantine and one scope-separated identical-text case. Keep the original files unchanged while testing the proposed policy.

## Check your reasoning

<details><summary>Why can identical body text produce different document identities?</summary><p>Tenant, ACL, source namespace and business identifier can differ. Content equality does not establish shared identity or permission to merge records.</p></details>
<details><summary>When may a missing ID use a deterministic fallback?</summary><p>Only when that source contract explicitly permits it. The fallback remains stable for unchanged normalised content but cannot automatically connect later edits to the same business document.</p></details>
<details><summary>Why keep source update time separate from ingestion time?</summary><p>One describes the source record. The other describes this processing run. Including ingestion time in content identity would make an unchanged rerun appear to be a new revision.</p></details>

## References

Expanded from Day 1 of the [local ingestion source](../../../../../crash_courses/messy_data_ingestion_crash_course.html). Tenant/revision fields, explicit scope defaults, profiling checks and the fictional corpus are authored additions. The [lab](../lab/README.md) carries the mapping and implementation work.

Primary references checked 8 December 2026: [Python CSV field behaviour](https://docs.python.org/3.12/library/csv.html) and [SHA-256 interfaces](https://docs.python.org/3.12/library/hashlib.html).
