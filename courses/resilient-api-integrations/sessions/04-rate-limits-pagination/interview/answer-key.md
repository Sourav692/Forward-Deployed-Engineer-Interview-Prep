# R04: separate answer key

Use after attempting the prompts. Give 0 for an incorrect/unsupported answer, 1 for a partial mechanism and 2 for an accurate explanation tied to evidence and a stated limit. This is session feedback, not a course readiness rubric.

## R-Q05

Objectives: R04-A.

Missing uses bounded jitter. Integer/date values produce nonnegative delays, with past dates at zero. Invalid values stop explicitly.

Follow-up evidence: Stop with a budget failure without sleeping or calling early. Safety and attempt limits also remain in force.

Critical failure: an answer that authorizes unsupported write replay, invents cancellation/durability guarantees, hides sensitive evidence or changes test expectations does not pass. Otherwise award partial credit for a correct mechanism missing its demonstrated boundary.

Remediation: revisit the [theory](../theory/README.md) and [lab checks](../lab/README.md), reproduce the relevant case, then answer with the observed caller result.

## R-Q12

Objectives: R04-B.

Publish records, snapshot, cursor and completion in one validated document via same-directory atomic replacement. Preserve the old state until it succeeds.

Follow-up evidence: The prior complete page remains authoritative and the temporary file is cleaned. State the single-writer/process-interruption limit.

Critical failure: an answer that authorizes unsupported write replay, invents cancellation/durability guarantees, hides sensitive evidence or changes test expectations does not pass. Otherwise award partial credit for a correct mechanism missing its demonstrated boundary.

Remediation: revisit the [theory](../theory/README.md) and [lab checks](../lab/README.md), reproduce the relevant case, then answer with the observed caller result.

## R-Q18

Objectives: R04-A/B.

Local sleep delays only that caller. Propose shared admission or a queue/token allocation tied to the actual quota scope, with fairness, persistence and concurrency rules.

Follow-up evidence: The shared policy must define restart and lease/recovery behavior. A local header log is not coordinated rate limiting.

Critical failure: an answer that authorizes unsupported write replay, invents cancellation/durability guarantees, hides sensitive evidence or changes test expectations does not pass. Otherwise award partial credit for a correct mechanism missing its demonstrated boundary.

Remediation: revisit the [theory](../theory/README.md) and [lab checks](../lab/README.md), reproduce the relevant case, then answer with the observed caller result.

## R-Q23

Objectives: R04-A/B.

Use the existing hint callback. Validate snapshot/scope, atomically publish one document and resume from the committed cursor. Run the interruption and replace-failure cases.

Follow-up evidence: Merge an exact duplicate once. Reject conflicting required data before publication. Add both regressions.

Critical failure: an answer that authorizes unsupported write replay, invents cancellation/durability guarantees, hides sensitive evidence or changes test expectations does not pass. Otherwise award partial credit for a correct mechanism missing its demonstrated boundary.

Remediation: revisit the [theory](../theory/README.md) and [lab checks](../lab/README.md), reproduce the relevant case, then answer with the observed caller result.
