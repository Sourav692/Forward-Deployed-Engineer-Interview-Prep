# I05: separate answer key

Use after attempting the prompts. Award 0 for an incorrect/unsupported answer, 1 for a partial mechanism and 2 for an accurate explanation with evidence and a stated limit. This is session feedback, not final readiness scoring.

## I-Q06

Objectives: I05-A.

First run new=9, updated=0, unchanged=0. Rerun unchanged=9. Accepted is a subtotal of new/updated/unchanged. The disjoint sum adds those plus duplicate/quarantine.

Follow-up evidence: A new revision of that known identity is updated. It is counted once within accepted and once in the disjoint terminal ledger, not added as another record.

Critical failure: silently losing input, merging access scopes, inventing source meaning or claiming unsupported publication/readiness guarantees. Give partial credit when the mechanism is correct but its evidence or limits are missing.

Remediation: revisit [theory](../theory/README.md) and [lab checks](../lab/README.md), reproduce the boundary and explain the observed result.

Misconception: Accepted and updated are disjoint counters that should both be added to read counts.

## I-Q07

Objectives: I05-A/B.

All run files must finish before atomic CURRENT replacement. A complete diagnostic snapshot can still represent partial data and returns the defined status.

Follow-up evidence: The old pointer stays unchanged and an INCOMPLETE stage remains visible. Consumers must not enumerate staging directories as successful runs.

Critical failure: silently losing input, merging access scopes, inventing source meaning or claiming unsupported publication/readiness guarantees. Give partial credit when the mechanism is correct but its evidence or limits are missing.

Remediation: revisit [theory](../theory/README.md) and [lab checks](../lab/README.md), reproduce the boundary and explain the observed result.

Misconception: Writing each output file successfully in turn publishes one complete atomic snapshot.

## I-Q13

Objectives: I05-A/B.

The equation double-counts updates. Use defined disjoint outcomes. Stage the full run and publish a pointer last so mixed files are not exposed.

Follow-up evidence: Keep the old pointer. A complete unpointed run is an inspectable orphan, not an automatically published replacement.

Critical failure: silently losing input, merging access scopes, inventing source meaning or claiming unsupported publication/readiness guarantees. Give partial credit when the mechanism is correct but its evidence or limits are missing.

Remediation: revisit [theory](../theory/README.md) and [lab checks](../lab/README.md), reproduce the boundary and explain the observed result.

Misconception: A partial overwrite and an overlapping accepted/updated ledger prove completeness.

## I-Q19

Objectives: I05-A/B.

Retain known outcomes and a separate failed-remainder record. Retry from a deliberate source snapshot after fixing the cause, with stable identity and prior published state.

Follow-up evidence: Treat it as a new explicitly identified source input, retaining earlier failure evidence. Do not invent old missing counts or silently edit the preserved export.

Critical failure: silently losing input, merging access scopes, inventing source meaning or claiming unsupported publication/readiness guarantees. Give partial credit when the mechanism is correct but its evidence or limits are missing.

Remediation: revisit [theory](../theory/README.md) and [lab checks](../lab/README.md), reproduce the boundary and explain the observed result.

Misconception: An unknown failed remainder can be assigned a count and silently replaced in place.
