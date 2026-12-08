---
title: "Export reproducible chunks with full source metadata"
subtitle: "Keep document revision, access scope and publication evidence through the indexing handoff."
track: Engineering crash courses
module_group: Messy Data Ingestion
module_code: I06
module_name: Export reproducible chunks with full source metadata
lesson: 1
lessons: ["Export reproducible chunks with full source metadata"]
level: intermediate
reading_time: "10 min"
source: "Messy Data Ingestion source, expanded course checkpoint"
author: Sourav Banerjee
last_updated: "8 December 2026"
tags: [Python, ingestion, provenance]
---

## A chunk can outlive the metadata that made it safe

A chunk constructor copies text and a title but defaults missing ACL to an empty list. It also builds the chunk ID from document ID and position alone. A later revision can reuse that ID even though its content and permissions changed. An indexing handoff needs a stronger identity and metadata contract.

A **chunk** is a derived piece of a canonical document. The document remains the source of truth. A **chunking policy** states boundary, size, overlap and identity rules. Changing that policy can change the derived records even when source text is unchanged.

> **What you'll learn**
>
> - Prefer structural boundaries and enforce a declared character-size/overlap policy.
> - Preserve revision, timestamps, source location and access scope in every chunk.
> - Complete and defend a directory-to-JSONL CLI under faults and changed source contracts.

## Preserve the complete pipeline and its branches

Figure 1 retains the original source's text diagram exactly. Its compact branch placement combines validation with later pipeline stages. This implementation quarantines parse/schema failures before identity and deduplication, then writes duplicate mappings separately.

<figure class="diagram" markdown="0"><div class="dg"><svg xmlns="http://www.w3.org/2000/svg" width="684.8" height="106" viewBox="0 0 684.8 106" role="img" aria-label="Original ingestion pipeline"><desc>Raw files → Parse → Canonicalize → Validate → Deduplicate
                              ├─ invalid → Quarantine + reason
                              └─ valid → Chunk → JSONL/index handoff</desc><text style="font-family:var(--mono);font-size:16px;fill:currentColor" xml:space="preserve"><tspan x="16" y="26">Raw files → Parse → Canonicalize → Validate → Deduplicate</tspan>
<tspan x="16" y="52">                              ├─ invalid → Quarantine + reason</tspan>
<tspan x="16" y="78">                              └─ valid → Chunk → JSONL/index handoff</tspan></text></svg></div></figure>

*Figure 1: Original source pipeline, retained as text with its invalid and valid branches.*

The independent CLI reads mixed files, canonicalises and validates known records, deduplicates scoped revisions, derives chunks and prepares JSONL plus a summary. Quarantine and file failure evidence remain in the same published run. A failure in output preparation cannot advance CURRENT.

## Derive bounded chunks from canonical text

The course uses an authored character policy: a target maximum of 180 Unicode characters and overlap of 30 characters. These are illustrative fixture settings, not measured retrieval recommendations or token limits. A long paragraph first prefers a heading or paragraph boundary, then whitespace, then a hard cut when necessary.

**Overlap** repeats a limited suffix in the next chunk to retain nearby context. It is measured in characters here and can begin within a word. Start/end offsets identify each exact slice. Tests require complete character coverage, no oversized chunk and forward progress even when overlap is close to the size limit.

Figure 2 shows the derived-record boundary after the canonical revision is established.

```mermaid
flowchart LR
    D["Canonical revision"] --> C["Policy-bound chunks"]
    C --> O["Published JSONL snapshot"]
```

*Figure 2: Chunks inherit document meaning and access metadata before they become output records.*

The boundary preference avoids separating the tested section heading from its following body. An oversized unbroken string still needs a hard character cut. This heuristic does not understand language semantics or guarantee that every chunk is independently answerable. A token-aware or domain-aware policy would need its own version and evaluation.

## Define identity and inherited metadata together

The chunk ID fingerprints revision ID, the complete chunking-policy identity, chunk index and chunk text. Policy identity includes version, size and overlap. A later ingestion time does not enter that fingerprint. A changed source revision or policy therefore cannot silently reuse the same derived IDs.

Table 1 distinguishes inherited document evidence from chunk-specific fields.

| Evidence | Chunk policy |
| --- | --- |
| Document/revision IDs | Preserve scoped parent identity |
| Title, source URI and physical source location | Copy provenance |
| Created, updated and ingestion times | Copy values, including explicit null source times |
| Source namespace, source ID and record type | Copy canonical metadata |
| Tenant and nonempty ACL | Preserve and reject unknown access scope |
| Document content hash | Retain parent-body fingerprint |
| Chunk content hash | Fingerprint this slice separately |
| Index, offsets and policy ID | Describe derivation precisely |

*Table 1: Parent content identity and slice content identity serve different checks.*

The source fragment omitted timestamps and defaulted missing ACL, despite the prose requiring traceability and access preservation. The reference repairs both gaps. Its ID also includes revision/policy instead of only document and index. These corrections are explicit and tested rather than hidden behind a successful export.

An index consuming a new revision or policy needs a replacement/upsert/deletion contract for old derived records. The core exports snapshots and does not claim to delete stale records from an external index.

## Evaluate the independent CLI against observable outputs

The core fixture produces nine canonical revisions and fifteen chunks under the default policy, one duplicate receipt and twelve quarantined known records. Three separate file failures prevent a clean-data claim. The different acceptance fixture has seven known records, four accepted revisions, one duplicate, two quarantines and four chunks. These are actual reference results for fictional fixtures, not performance benchmarks.

The CLI returns zero for a complete clean run, three for a complete run with quarantines/file failures, one for a run/publication failure and two for invalid command usage. A completed partial-data run still publishes its full diagnostic snapshot. A publication failure keeps the previous pointer. Output is forbidden inside the input directory.

The capstone composes reviewed earlier checkpoints explicitly while the selected candidate owns chunking and orchestration. It must preserve the immutable-input check, previous-snapshot comparison and defined caller outcome. A renamed body field and changed ACL representation remain quarantined under v1, then require an approved mapping/encoding change for v2.

## Defend the handoff and extensions

Retain runnable Python, original/changed regression evidence, a pipeline diagram, a short decision record and a two-minute explanation. Diagnose the unfamiliar chunker defect before reading its key. Passing automated checks is implementation evidence. Personal timing and unaided interview performance remain separate. Use the [cumulative mock](../../../interview/mock-interview.md) and [rubric](../../../interview/rubric.md) for an observed assessment with provisional thresholds.

Optional incremental work compares explicit complete snapshots or deletion events and emits upsert/delete intent. Absence from a partial export cannot establish deletion. The memory experiment measures the reader separately from retained records. The current deduplication holds revisions and performs pairwise near-duplicate review, which can grow quadratically in comparisons. A disk-backed state design is a proposal, not a property of this implementation.

The [production discussion](../../../interview/production-discussion.md) asks which indexed chunks must go when an ACL changes, why an export that ends early cannot justify deletions, and which local assumption breaks when a second writer replaces CURRENT. The [remediation map](../../../interview/remediation.md) points each weak objective to a further lab or card exercise.

## Check your reasoning

<details><summary>Why include policy and revision in chunk identity?</summary><p>The same business document can produce different chunks after content or boundary rules change. Distinct derived identities prevent accidental reuse across those changes.</p></details>
<details><summary>Why preserve null source timestamps rather than inventing them?</summary><p>A missing optional source time is evidence. Ingestion time describes processing and cannot replace a source event time without changing its meaning.</p></details>
<details><summary>When may an incremental manifest emit a deletion?</summary><p>Only when the source contract establishes absence from a complete scoped snapshot or supplies an explicit deletion event. A partial export does not establish that the record was deleted.</p></details>

## References

Expanded from Day 6, the chunk fragment, original pipeline diagram and review checklist in the [local ingestion source](../../../../../crash_courses/messy_data_ingestion_crash_course.html). Revision/policy chunk IDs, required scope/timestamps, fault tests, exit codes and the different fixture are authored additions or disclosed repairs. The [lab](../lab/README.md) carries implementation and CLI commands.

Primary references checked 8 December 2026: [Python SHA-256](https://docs.python.org/3.12/library/hashlib.html) and [JSON serialisation](https://docs.python.org/3.12/library/json.html).
