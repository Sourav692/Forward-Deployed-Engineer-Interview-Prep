# I02: separate answer key

Use after attempting the prompts. Award 0 for an incorrect/unsupported answer, 1 for a partial mechanism and 2 for an accurate explanation with evidence and a stated limit. This is session feedback, not final readiness scoring.

## I-Q02

Objectives: I02-A.

Use the CSV format reader to count logical rows and reader line positions. Embedded quoted newlines belong to that one row.

Follow-up evidence: That blank line is part of the quoted field, not a separate ignored-line event. Only blank rows outside a record get the separate count.

Critical failure: silently losing input, merging access scopes, inventing source meaning or claiming unsupported publication/readiness guarantees. Give partial credit when the mechanism is correct but its evidence or limits are missing.

Remediation: revisit [theory](../theory/README.md) and [lab checks](../lab/README.md), reproduce the boundary and explain the observed result.

Misconception: A physical CSV line is always one logical record.

## I-Q03

Objectives: I02-A/B.

Iteration avoids materialising all reader output, but large records/documents still require memory. UTF-8 preflight uses fixed blocks and an additional pass.

Follow-up evidence: Whole-pipeline state can grow with record count, and pairwise review comparisons can grow quadratically. Measure and propose a separate state/index design.

Critical failure: silently losing input, merging access scopes, inventing source meaning or claiming unsupported publication/readiness guarantees. Give partial credit when the mechanism is correct but its evidence or limits are missing.

Remediation: revisit [theory](../theory/README.md) and [lab checks](../lab/README.md), reproduce the boundary and explain the observed result.

Misconception: Iterator readers bound all downstream identity and similarity state.

## I-Q10

Objectives: I02-B.

Emit explicit located record errors and blank counts for JSONL. Stop the CSV remainder with a separate file failure and preserve the two known records.

Follow-up evidence: Keep the already yielded object and report read_error with records_before=1. Do not invent the unknown remaining record count.

Critical failure: silently losing input, merging access scopes, inventing source meaning or claiming unsupported publication/readiness guarantees. Give partial credit when the mechanism is correct but its evidence or limits are missing.

Remediation: revisit [theory](../theory/README.md) and [lab checks](../lab/README.md), reproduce the boundary and explain the observed result.

Misconception: A damaged CSV remainder has trustworthy record boundaries after splitting by newline.

## I-Q16

Objectives: I02-A/B.

JSONL can isolate a bad byte line and continue. CSV preflight rejects undecodable files, and broken quoting ends an uncertain remainder. Preserve locations/reasons.

Follow-up evidence: Track buffered decoder bytes when calculating the bad byte offset. Add a boundary regression instead of relying on an in-block example.

Critical failure: silently losing input, merging access scopes, inventing source meaning or claiming unsupported publication/readiness guarantees. Give partial credit when the mechanism is correct but its evidence or limits are missing.

Remediation: revisit [theory](../theory/README.md) and [lab checks](../lab/README.md), reproduce the boundary and explain the observed result.

Misconception: Record-level recovery is safe for every damaged encoding or quoting boundary.
