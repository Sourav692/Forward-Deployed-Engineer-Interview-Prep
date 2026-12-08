# R02: separate answer key

Use after attempting the prompts. Give 0 for an incorrect/unsupported answer, 1 for a partial mechanism and 2 for an accurate explanation tied to evidence and a stated limit. This is session feedback, not a course readiness rubric.

## R-Q02

Objectives: R02-A.

Return only canonical required fields for the extra-field case. Missing title becomes LegacyBadResponse after one call. HTTP success does not establish a usable payload.

Follow-up evidence: Reject the incompatible type without retry. Add a regression for the required-field change.

Critical failure: an answer that authorizes unsupported write replay, invents cancellation/durability guarantees, hides sensitive evidence or changes test expectations does not pass. Otherwise award partial credit for a correct mechanism missing its demonstrated boundary.

Remediation: revisit the [theory](../theory/README.md) and [lab checks](../lab/README.md), reproduce the relevant case, then answer with the observed caller result.

Misconception: HTTP 200 proves the response satisfies the canonical ticket contract.

## R-Q03

Objectives: R02-B.

Each outgoing phase is at most one second. Their separate enforcement does not guarantee one second end-to-end. The wrapper bounds scheduling and rejects a late result.

Follow-up evidence: A read inactivity limit can permit a longer total stream. Strict cancellation needs another execution/transport design.

Critical failure: an answer that authorizes unsupported write replay, invents cancellation/durability guarantees, hides sensitive evidence or changes test expectations does not pass. Otherwise award partial credit for a correct mechanism missing its demonstrated boundary.

Remediation: revisit the [theory](../theory/README.md) and [lab checks](../lab/README.md), reproduce the relevant case, then answer with the observed caller result.

Misconception: A read inactivity timeout is a strict end-to-end operation deadline.

## R-Q10

Objectives: R02-A/B.

Map status/transport errors at the wrapper boundary with safe generic messages, preserve safe context, and close the reusable client explicitly. Keep raw status available to the later retry owner.

Follow-up evidence: Reject non-object shape as LegacyBadResponse before accessing ticket fields. Add separate closure and schema checks.

Critical failure: an answer that authorizes unsupported write replay, invents cancellation/durability guarantees, hides sensitive evidence or changes test expectations does not pass. Otherwise award partial credit for a correct mechanism missing its demonstrated boundary.

Remediation: revisit the [theory](../theory/README.md) and [lab checks](../lab/README.md), reproduce the relevant case, then answer with the observed caller result.

Misconception: Leaking a transport exception gives a stable, safe caller contract and closes resources.

## R-Q16

Objectives: R02-A.

A worker can reuse one configured, closable client and its pooling resources. One-off calls repeat setup but isolate ownership. Do not invent latency savings.

Follow-up evidence: A one-off probe can suit per-call ownership. Closure, timeout and auth rules still apply.

Critical failure: an answer that authorizes unsupported write replay, invents cancellation/durability guarantees, hides sensitive evidence or changes test expectations does not pass. Otherwise award partial credit for a correct mechanism missing its demonstrated boundary.

Remediation: revisit the [theory](../theory/README.md) and [lab checks](../lab/README.md), reproduce the relevant case, then answer with the observed caller result.

Misconception: Constructing a client per call is always required for isolation or always too slow.
