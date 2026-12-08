# I03: separate answer key

Use after attempting the prompts. Award 0 for an incorrect/unsupported answer, 1 for a partial mechanism and 2 for an accurate explanation with evidence and a stated limit. This is session feedback, not final readiness scoring.

## I-Q04

Objectives: I03-A.

Use canonical composition, actual newlines and the declared whitespace policy. Preserve body structure. Convert the helpdesk time through its approved zone and retain the original.

Follow-up evidence: Quarantine ambiguous_timezone. Do not assign the laptop zone or UTC silently.

Critical failure: silently losing input, merging access scopes, inventing source meaning or claiming unsupported publication/readiness guarantees. Give partial credit when the mechanism is correct but its evidence or limits are missing.

Remediation: revisit [theory](../theory/README.md) and [lab checks](../lab/README.md), reproduce the boundary and explain the observed result.

Misconception: Normalisation may flatten indentation, paragraphs, punctuation and case without a policy.

## I-Q11

Objectives: I03-A/B.

Assert actual newline characters and indentation. Apply only declared source ACL encodings and report changed types rather than coercing them.

Follow-up evidence: An approved alias still needs conflict handling. Quarantine differing supplied aliases instead of silently preferring one.

Critical failure: silently losing input, merging access scopes, inventing source meaning or claiming unsupported publication/readiness guarantees. Give partial credit when the mechanism is correct but its evidence or limits are missing.

Remediation: revisit [theory](../theory/README.md) and [lab checks](../lab/README.md), reproduce the boundary and explain the observed result.

Misconception: Any string ACL encoding and differing aliases can be silently coerced or selected.

## I-Q17

Objectives: I03-A/B.

Reproduce rejection under v1, approve explicit alias/encoding rules under a separately versioned source contract, and retain regressions. Keep source data immutable.

Follow-up evidence: A documented field name does not resolve timestamp ambiguity. Keep that separate decision open and quarantine required uncertain times.

Critical failure: silently losing input, merging access scopes, inventing source meaning or claiming unsupported publication/readiness guarantees. Give partial credit when the mechanism is correct but its evidence or limits are missing.

Remediation: revisit [theory](../theory/README.md) and [lab checks](../lab/README.md), reproduce the boundary and explain the observed result.

Misconception: A newly documented alias also resolves an unspecified or ambiguous timezone.

## I-Q22

Objectives: I03-A/B.

Assert exact text and UTC values, preserve originals, and emit named issues for required violations. Do not use blanket lowercase or whitespace flattening.

Follow-up evidence: Reject ambiguous/nonexistent local time under this contract. A later approved fold/disambiguation policy would require an explicit change.

Critical failure: silently losing input, merging access scopes, inventing source meaning or claiming unsupported publication/readiness guarantees. Give partial credit when the mechanism is correct but its evidence or limits are missing.

Remediation: revisit [theory](../theory/README.md) and [lab checks](../lab/README.md), reproduce the boundary and explain the observed result.

Misconception: Literal backslash-n separators preserve real line structure and ambiguous local times.
