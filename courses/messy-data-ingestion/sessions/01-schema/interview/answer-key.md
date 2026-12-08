# I01: separate answer key

Use after attempting the prompts. Award 0 for an incorrect/unsupported answer, 1 for a partial mechanism and 2 for an accurate explanation with evidence and a stated limit. This is session feedback, not final readiness scoring.

## I-Q01

Objectives: I01-A/B.

Explain all field meanings, aliases, required/optional values and provenance. Ingestion time is operational and excluded from content identity.

Follow-up evidence: Its contract requires an ID, so quarantine it. A content fallback is allowed only for an explicitly different source policy and has revision-linkage limits.

Critical failure: silently losing input, merging access scopes, inventing source meaning or claiming unsupported publication/readiness guarantees. Give partial credit when the mechanism is correct but its evidence or limits are missing.

Remediation: revisit [theory](../theory/README.md) and [lab checks](../lab/README.md), reproduce the boundary and explain the observed result.

Misconception: Ingestion time belongs in content identity, and all source fields have the same meaning.

## I-Q09

Objectives: I01-B.

Missing/empty scope is unknown access, and content equality does not establish shared identity. Reject unknown scope and preserve tenant/ACL boundaries.

Follow-up evidence: Apply that explicit source-specific default only to its declared runbooks. It does not make other missing ACLs public.

Critical failure: silently losing input, merging access scopes, inventing source meaning or claiming unsupported publication/readiness guarantees. Give partial credit when the mechanism is correct but its evidence or limits are missing.

Remediation: revisit [theory](../theory/README.md) and [lab checks](../lab/README.md), reproduce the boundary and explain the observed result.

Misconception: An empty or missing ACL means public, and equal text authorises cross-tenant merging.

## I-Q15

Objectives: I01-A/B.

Keep open questions and quarantine ambiguous values. Do not infer meaning from one sample or laptop locale. Record the proposed mapping separately.

Follow-up evidence: Version the explicit format/alias change, demonstrate the earlier failure and add regression evidence. Keep source bytes unchanged.

Critical failure: silently losing input, merging access scopes, inventing source meaning or claiming unsupported publication/readiness guarantees. Give partial credit when the mechanism is correct but its evidence or limits are missing.

Remediation: revisit [theory](../theory/README.md) and [lab checks](../lab/README.md), reproduce the boundary and explain the observed result.

Misconception: An unfamiliar field name or timestamp format can be safely guessed from one example.

## I-Q21

Objectives: I01-A/B.

Focused answer: use a JSONL fixture where one record omits a field and another sets it to `null` (CSV cannot express null; an empty cell is an empty string). The reference `profile` counts both cases in `missing`, so the regression tells them apart through `fields`: an explicit null adds `NoneType` to the field's observed types, and an absent key adds nothing. If a decision needs separate counts, add an `absent` counter beside `missing` without changing existing expectations. State that the observation does not decide whether null means "cleared" or "unknown". The tenant, alias and unknown-field rules stay owner decisions, not inferred mappings.

Full I01 evidence, kept separately: Report observed types/errors without guessing policy, retain all source fields in the dictionary and flag unresolved mappings. Run the I01 suite.

Follow-up evidence: Retain the file inventory with zero records. Do not invent a document, blank line or data failure.

Critical failure: silently losing input, merging access scopes, inventing source meaning or claiming unsupported publication/readiness guarantees. Give partial credit when the mechanism is correct but its evidence or limits are missing.

Remediation: revisit [theory](../theory/README.md) and [lab checks](../lab/README.md), reproduce the boundary and explain the observed result.

Misconception: An empty/header-only source needs an invented blank/error record to appear in inventory.
