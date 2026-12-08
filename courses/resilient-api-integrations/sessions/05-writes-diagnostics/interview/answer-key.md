# R05: separate answer key

Use after attempting the prompts. Give 0 for an incorrect/unsupported answer, 1 for a partial mechanism and 2 for an accurate explanation tied to evidence and a stated limit. This is session feedback, not a course readiness rubric.

## R-Q06

Objectives: R05-A.

Retain the same key and payload, then replay the stored result with one effect. The client must know the service supports the contract.

Follow-up evidence: This in-memory simulator loses keys on restart. Durable retention and atomic effect/key storage are proposed production requirements.

Critical failure: an answer that authorizes unsupported write replay, invents cancellation/durability guarantees, hides sensitive evidence or changes test expectations does not pass. Otherwise award partial credit for a correct mechanism missing its demonstrated boundary.

Remediation: revisit the [theory](../theory/README.md) and [lab checks](../lab/README.md), reproduce the relevant case, then answer with the observed caller result.

Misconception: A client-generated header alone creates durable server-side idempotency.

## R-Q07

Objectives: R05-B.

Emit two attempt events and one final event. Count two requests, one retry and one operation. Keep body/auth/key/exception text out.

Follow-up evidence: The successful transport attempt remains visible, but the final outcome becomes bad_response. Do not erase the received 200.

Critical failure: an answer that authorizes unsupported write replay, invents cancellation/durability guarantees, hides sensitive evidence or changes test expectations does not pass. Otherwise award partial credit for a correct mechanism missing its demonstrated boundary.

Remediation: revisit the [theory](../theory/README.md) and [lab checks](../lab/README.md), reproduce the relevant case, then answer with the observed caller result.

Misconception: Operations, actual requests, and retries are interchangeable counters.

## R-Q13

Objectives: R05-A/B.

Fresh keys can create separate effects. Retain one supported key/payload. Build log records from an allowlist and assert sentinels absent while correlation fields remain.

Follow-up evidence: The declared service returns 409 for same scoped key with changed payload. Surface conflict and stop.

Critical failure: an answer that authorizes unsupported write replay, invents cancellation/durability guarantees, hides sensitive evidence or changes test expectations does not pass. Otherwise award partial credit for a correct mechanism missing its demonstrated boundary.

Remediation: revisit the [theory](../theory/README.md) and [lab checks](../lab/README.md), reproduce the relevant case, then answer with the observed caller result.

Misconception: A fresh idempotency key per retry preserves one business operation.

## R-Q19

Objectives: R05-A/B.

Stop with UnsafeWrite and preserve safe attempt/request context. Propose lookup by a documented business identifier or receipt before resubmission. Avoid claiming the write failed.

Follow-up evidence: A documented receipt can provide reconciliation evidence. Its lookup, retention and terminal states still need tests.

Critical failure: an answer that authorizes unsupported write replay, invents cancellation/durability guarantees, hides sensitive evidence or changes test expectations does not pass. Otherwise award partial credit for a correct mechanism missing its demonstrated boundary.

Remediation: revisit the [theory](../theory/README.md) and [lab checks](../lab/README.md), reproduce the relevant case, then answer with the observed caller result.

Misconception: The absence of a response authorises another unsupported write.
