# R06: separate answer key

Use after attempting the prompts. Give 0 for an incorrect/unsupported answer, 1 for a partial mechanism and 2 for an accurate explanation tied to evidence and a stated limit. This is session feedback, not a course readiness rubric.

## R-Q08

Objectives: R06-A.

Validate input, invoke one bounded owner, decode/schema-check success, translate failures, emit per-call attempts and one final event. Count actual work separately.

Follow-up evidence: Reject the late result as budget failure. Synchronous enforcement cannot undo an effect or cancel every in-flight call.

Critical failure: an answer that authorizes unsupported write replay, invents cancellation/durability guarantees, hides sensitive evidence or changes test expectations does not pass. Otherwise award partial credit for a correct mechanism missing its demonstrated boundary.

Remediation: revisit the [theory](../theory/README.md) and [lab checks](../lab/README.md), reproduce the relevant case, then answer with the observed caller result.

## R-Q14

Objectives: R06-B.

The planted wrapper starts the full policy twice. The fixture produces six calls and 2.4 seconds. Remove the extra owner and preserve one budget. See the separate repair after attempting.

Follow-up evidence: One owner produces three calls and 1.2 seconds, then RetryExhausted. Do not reset the caller budget after final policy failure.

Critical failure: an answer that authorizes unsupported write replay, invents cancellation/durability guarantees, hides sensitive evidence or changes test expectations does not pass. Otherwise award partial credit for a correct mechanism missing its demonstrated boundary.

Remediation: revisit the [theory](../theory/README.md) and [lab checks](../lab/README.md), reproduce the relevant case, then answer with the observed caller result.

## R-Q20

Objectives: R06-A/B.

Adapt the service field at one canonical ticket boundary, used by both single reads and pages. Preserve caller id and test changed page boundaries under the declared cursor contract.

Follow-up evidence: Reject ambiguity as bad response. Do not silently choose one identifier or assume all real provider cursors share the toy rule.

Critical failure: an answer that authorizes unsupported write replay, invents cancellation/durability guarantees, hides sensitive evidence or changes test expectations does not pass. Otherwise award partial credit for a correct mechanism missing its demonstrated boundary.

Remediation: revisit the [theory](../theory/README.md) and [lab checks](../lab/README.md), reproduce the relevant case, then answer with the observed caller result.

## R-Q24

Objectives: R06-A/B.

Run the full R06 behavior suite on --variant starter, retain changed-contract evidence and explain one remaining production limit. Reference tests include actual HTTP and deterministic cases.

Follow-up evidence: Pass only remaining time to each page. Preserve the last committed state and stop on exhausted budget. A later run resumes from that checkpoint.

Critical failure: an answer that authorizes unsupported write replay, invents cancellation/durability guarantees, hides sensitive evidence or changes test expectations does not pass. Otherwise award partial credit for a correct mechanism missing its demonstrated boundary.

Remediation: revisit the [theory](../theory/README.md) and [lab checks](../lab/README.md), reproduce the relevant case, then answer with the observed caller result.
