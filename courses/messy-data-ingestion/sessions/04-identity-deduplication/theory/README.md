---
title: "Deduplicate records without crossing access boundaries"
subtitle: "Separate document identity, content revisions, exact duplicates, and review candidates."
track: Engineering crash courses
module_group: Messy Data Ingestion
module_code: I04
module_name: Identity and deduplication
lesson: 1
lessons: ["Deduplicate records without crossing access boundaries"]
level: intermediate
reading_time: "11 min"
source: "Messy Data Ingestion source, Day 4; expanded pilot"
author: Sourav Banerjee
last_updated: "8 December 2026"
tags: [identity, deduplication, lineage, access]
---

## Identical text can belong to different records

Two tenants export the same password-reset instruction. A pipeline hashes the text and keeps one copy. The remaining record now has one tenant's access metadata, while the discarded input belonged to another tenant. Text equality did not establish that the records could safely merge.

**Document identity** names a business record. A **content fingerprint** describes the normalized text. A **revision identity** names one version of a document under a declared versioning policy. Keeping those concepts separate lets a pipeline detect repeated exports while preserving business identity and access scope.

> **What you'll learn**
>
> - Derive stable scoped identities using durable source IDs or a declared fallback.
> - Retain revisions and map exact duplicate receipts to their canonical revision.
> - Flag possible matches for review without merging across tenant or access boundaries.

The pilot supplies normalized records as the earlier parsing/validation checkpoint. Raw inputs stay unchanged. This session does not implement the later quarantine writer or a vector index. Its policies are explicit course design choices built from the source requirements.

## Prefer durable IDs inside a scope

A **durable source ID** remains attached to a business record when its content changes. The pilot combines the source system, tenant, normalized access-principal set, and source record ID into a deterministic document key. The access list is ordered consistently and repeated entries are removed. Changing the list's order therefore does not invent another document, while changing its membership changes the scope.

Figure 1 separates this document key from the revision key. The pilot's revision policy includes normalized title and text content. A timestamp-only change does not create a new revision.

```mermaid
flowchart LR
    K["Source ID and scope"] -->|Stable serialization| D["Document identity"]
    D --> R["Revision identity"]
    T["Title and text fingerprint"] --> R
```

*Figure 1: A durable business key survives content changes while revision identity changes with the declared content.*

The implementation uses SHA-256 over deterministic serialized values. Python's built-in string hash is unsuitable for persisted identifiers because hash randomization can change it between processes. Cryptographic fingerprints also do not supply authorization: the original access metadata must remain attached to the record and be enforced by downstream consumers.

Retaining every distinct revision is the chosen policy here. A later indexing handoff may choose a current version, retain history, or support both. This pilot does not infer that the last input row is the newest version. That would require a trusted ordering or revision contract.

Changing access-principal membership changes the scoped identity. A downstream index must explicitly replace or remove obsolete scope entries when access changes. Generating another ID does not by itself revoke an older entry. That propagation is a later pipeline responsibility, separate from this session's merge boundary.

## Make the missing-ID fallback explicit

Some notes lack a source record ID. The source proposes deriving a deterministic identity from normalized source, title, and content. This pilot also includes the same tenant/access boundary used for durable IDs.

Figure 2 shows the fallback's limitation. Text contributes to document identity itself, so an edit produces a different document identity. The pipeline cannot establish update continuity from that fallback alone.

```mermaid
flowchart LR
    S["Source and access scope"] --> D["Fallback document identity"]
    T["Normalized title and text"] --> D
    D --> R["Revision identity"]
```

*Figure 2: A deterministic fallback supports stable reruns of unchanged input but cannot recover a missing business key.*

The text checkpoint normalizes Unicode to NFC and actual line endings to newline characters. It preserves internal indentation and punctuation. Blank outer lines are removed, while horizontal whitespace remains part of the declared text policy. These decisions make the fingerprint reproducible without flattening meaningful structure.

Normalization is part of the identity contract. Changing that policy later can change hashes, even if the source export is unchanged. Version the pipeline and plan downstream replacement rather than silently treating new hashes as unrelated business events.

## Merge only the exact duplicate contract

An **exact duplicate receipt** is another input carrying the same scoped document and revision identity. The pilot keeps one canonical revision and records the duplicate receipt's source location, input index, original metadata, and canonical IDs. Selecting the canonical source location consistently makes repeated runs inspectable.

Table 1 traces the fictional nine-record fixture. Its two duplicate receipts collapse into seven retained revisions. Some retained records have identical text because their identity or access scope differs.

| Input relationship | Identity decision | Outcome |
|---|---|---|
| A1 appears in two exports with the same content | Same scoped document and revision | One retained revision and one duplicate mapping |
| A1 gains a changed instruction | Same document, different revision | Retain both revisions |
| B1 has A1's text but a different durable ID | Different business document | Retain and flag content match for review |
| Another tenant exports A1's text | Different scope | Retain separately |
| Administrator-only export matches support text | Different access-principal set | Retain separately |
| Missing-ID note appears twice unchanged | Same scoped fallback identity | One retained revision and one duplicate mapping |
| B2 slightly changes the instruction | Different document, similar text | Retain and possibly flag for review |

*Table 1: Content similarity supplements the identity contract instead of replacing it.*

Duplicate mappings preserve **lineage**, the connection from an input receipt to the output it contributed to. A canonical record alone cannot explain which source export was suppressed. Keep the duplicate report alongside the normalized records so an operator can trace that decision and replay the original input.

Reconciliation for this validated checkpoint is read records equal retained revisions plus duplicate receipts. Missing access scope fails the batch before output instead of assuming the input is public. I05 adds per-record quarantine and its own explicit accounting policy. Reordering input should preserve document/revision IDs, but an input-position field naturally describes the supplied order.

## Keep near-duplicates as review evidence

A **near-duplicate candidate** shares enough terms with another retained record to justify investigation. The source requires review rather than automatic deletion. This pilot compares token sets with Jaccard similarity: the size of their intersection divided by the size of their union. The illustrative review threshold is 0.8, a course choice rather than a measured accuracy target.

Lowercasing is used only for this review signal. It does not rewrite the stored text or its exact content fingerprint. Identical content under different business IDs gets a content-match candidate instead of an automatic merge. Known revisions of the same business document do not need to be rediscovered as near-duplicate business records.

Candidate generation stays within the same source system and tenant/access boundary. A similarity score cannot authorize combining records from different scopes. The fixture includes tenant and ACL differences specifically to catch a **cross-scope merge failure**.

This small implementation compares pairs in memory. Its work grows quadratically with the number of retained revisions, and its identity state also grows with input size. It demonstrates the decision contract, not a claim of bounded-memory production processing. Larger collections need a candidate-generation strategy and durable state, explored in the optional performance extension.

## Test identity across reruns and changes

Table 2 lists the behaviors that a successful first run cannot establish. The subprocess check detects a process-dependent hash choice that an in-process rerun could miss.

| Change or failure | Required observation |
|---|---|
| Same validated input reruns | Same IDs, mappings, and counts |
| Input order reverses | Same retained document and revision IDs |
| Text or title changes under a durable ID | Document identity stays; revision changes |
| Only export timestamp changes | Identity and revision remain stable under this policy |
| ACL order changes | Equivalent principal set yields the same identity |
| Tenant, ACL membership, source, or business ID changes | Boundary remains distinct |
| New Python process starts | Persisted identifiers remain the same |
| ACL is missing or empty | Explicit contract failure before output |

*Table 2: Identity stability and access separation need change-based tests.*

The independent task adds another access principal and another export location. A correct implementation should preserve a distinct access boundary and extend lineage without inventing an extra canonical revision for an unchanged same-scope receipt.

## Check your reasoning

<details><summary>Why retain two business records with identical text?</summary><p>Their durable IDs or access boundaries can represent different business entities. A content fingerprint alone cannot establish identity equivalence. The pilot preserves both and uses a review candidate when they share the permitted comparison scope.</p></details>

<details><summary>What changes when a missing-ID note is edited?</summary><p>Its fallback document identity changes because normalized title and text contribute to that identity. The fallback is deterministic for unchanged input but cannot establish continuity across content changes. A durable source key or an explicit reconciliation process is needed.</p></details>

<details><summary>Why test hashes in a second Python process?</summary><p>An in-memory rerun can pass even when identifiers rely on process-randomized string hashes. A second process checks the persisted-identity requirement directly. Deterministic serialization and SHA-256 make the chosen policy reproducible.</p></details>

## References

Expanded from Day 4 of the [local ingestion source](../../../../../crash_courses/messy_data_ingestion_crash_course.html). The scoped key, title/text revision policy, strict access checkpoint, Jaccard review heuristic, and fictional fixture are authored additions. They preserve the source's durable-ID preference, deterministic fallback, exact hashing, revision choice, lineage, and reviewed near-duplicates.

Primary references checked 8 December 2026: [Python 3.12 SHA-256 interface](https://docs.python.org/3.12/library/hashlib.html) and [Python hash randomization](https://docs.python.org/3.12/reference/datamodel.html#object.__hash__). The review threshold and revision policy are course choices, not properties supplied by those APIs.
