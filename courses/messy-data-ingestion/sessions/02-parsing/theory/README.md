---
title: "Parse records without concealing damaged input"
subtitle: "Keep trustworthy record boundaries, source locations and visible file failures."
track: Engineering crash courses
module_group: Messy Data Ingestion
module_code: I02
module_name: Parse records without concealing damaged input
lesson: 1
lessons: ["Parse records without concealing damaged input"]
level: intermediate
reading_time: "10 min"
source: "Messy Data Ingestion source, expanded course checkpoint"
author: Sourav Banerjee
last_updated: "8 December 2026"
tags: [Python, ingestion, provenance]
---

## A physical line is not always a record

The first ticket description contains paragraph breaks inside a quoted CSV field. Splitting the file on newlines creates several false records. Later, an unterminated quote makes the remaining boundaries untrustworthy. A parser must distinguish an isolated bad record from a damaged remainder.

A **logical record** is the unit defined by the file format. A **physical line** is a newline-delimited portion of the file. JSON Lines uses one JSON value per nonblank physical line under this course's object contract. CSV can place several physical lines inside one quoted logical row.

> **What you'll learn**
>
> - Read JSONL, CSV and text/Markdown through located iterator items.
> - Continue after recoverable record errors and stop an untrustworthy file remainder.
> - Count blank lines and file failures without inventing missing record totals.

## Preserve format boundaries and source locations

Each parser item carries the source filename and a kind. A located record or record error also carries its logical record number and starting physical line. A file inventory event makes empty files visible. Blank physical lines and file failures remain separate kinds.

Figure 1 shows how the parser exposes evidence before canonical validation.

```mermaid
flowchart LR
    F["Source file"] --> P["Format reader"]
    P --> R["Located records"]
    P --> E["Visible failure evidence"]
```

*Figure 1: Parsing reports damaged input instead of disguising it as valid data or dropping it.*

Table 1 follows the corpus's first CSV rows. The multiline description keeps its embedded paragraph break.

| Observation | Logical record number | Starting physical line |
| --- | --- | --- |
| First quoted ticket | 1 | 2 |
| Next ticket | 2 | 5 |
| Another tenant's copy | 3 | 6 |
| Blank physical line | None | 9 |
| Short row with missing fields | 4, quarantined | 10 |
| Next complete row | 5 | 11 |

*Table 1: Logical row numbers and physical line positions support different investigations.*

A byte order mark at the start of a CSV header is handled by the declared decoder. Duplicate or blank header names are a file-contract failure. Short rows remain located record errors, and later trustworthy rows can continue. Parsing leaves values as source strings where CSV supplies strings. Field meanings and date conversion belong to I03.

## Recover from isolated JSONL errors

JSONL is read as bytes one physical line at a time. This permits an invalid UTF-8 line to become one located error while later lines continue. Malformed JSON and decoded arrays/null also become errors under the required object shape. A syntactically valid array is not a valid document object.

The corpus's kb.jsonl has one blank line, three parse/encoding/shape errors and five parsed objects. Nonblank lines consume logical record numbers even when invalid. Blank lines are counted separately. The parser retains a bounded raw excerpt for diagnosis rather than substituting an error dictionary into otherwise valid record data.

Quarantine output retains reason, filename and line. Later pipeline stages add version and processing time. The fictional excerpts are safe teaching data. Real quarantine storage would need controls appropriate to the source content it retains.

## Stop when the remainder cannot be counted safely

A strict CSV reader detects damaged quoting. In damaged.csv, two records are known before the third quoted row fails. The parser reports a file failure with records_before equal to two. It does not guess how many later lines represent complete records.

The CSV decoder checks UTF-8 before parsing. An undecodable CSV file becomes a file failure before any record is emitted. A later I/O failure preserves already observed records and reports a failed remainder. Unsupported formats, including the fictional PDF filename, remain visible file failures. PDF extraction is outside this core.

Table 2 distinguishes what can enter record reconciliation.

| Parser outcome | Record accounting | Continuation |
| --- | --- | --- |
| Parsed object | One known record | Continue |
| Malformed JSON or short CSV row | One quarantinable record | Continue when boundaries remain trustworthy |
| Blank physical line | Separate ignored-line count | Continue |
| Damaged CSV remainder | Separate file failure, unknown remaining count | Stop that file |
| Unreadable or unsupported file | Separate file failure | Continue other files |

*Table 2: An unknown file remainder must not become an invented rejected-record count.*

## State the memory and input assumptions

The readers yield items lazily. JSONL still buffers one physical line, CSV one logical row, and the text reader one document. A single huge row or document can therefore use substantial memory. UTF-8 preflight reads fixed blocks but adds a pass over CSV input. The full ingestion pipeline later retains identity/review state, so lazy readers alone do not make the whole pipeline constant-memory.

The input directory is flat and immutable during a run. Output belongs elsewhere. I06 checks source file hashes before and after processing, while unreadable contents remain explicitly unverified. An input changing during both reads and then returning to its old bytes could escape this simple check. Snapshot isolation or source locking would require another storage contract.

## Check your reasoning

<details><summary>Why is a malformed JSONL line recoverable while a damaged CSV quote may not be?</summary><p>JSONL's physical newline remains a known boundary. An open CSV quote can absorb subsequent physical lines, leaving the remainder's logical boundaries uncertain.</p></details>
<details><summary>How does an empty input file appear in the summary?</summary><p>A file inventory event records it without inventing a document, blank line or error. Zero records can be a valid observed result.</p></details>
<details><summary>Does an iterator prove bounded memory for the entire pipeline?</summary><p>No. Each row/document can be large, and deduplication/review state can grow with the input. Measure the actual stage and state, not only the reader interface.</p></details>

## References

Expanded from Day 2 and its JSONL fragment in the [local ingestion source](../../../../../crash_courses/messy_data_ingestion_crash_course.html). Explicit file events, encoding boundaries, strict CSV recovery and bounded excerpts repair the source's silent-drop/accounting gaps. Commands are in the [lab](../lab/README.md).

Primary references checked 8 December 2026: [Python CSV readers and line numbering](https://docs.python.org/3.12/library/csv.html) and [incremental decoding](https://docs.python.org/3.12/library/codecs.html#incremental-encoding-and-decoding).
