# R04: separate answer key

Use after attempting the prompts. Give 0 for an incorrect/unsupported answer, 1 for a partial mechanism and 2 for an accurate explanation tied to evidence and a stated limit. This is session feedback, not a course readiness rubric.

## R-Q05

Objectives: R04-A.

Missing uses bounded jitter. Integer/date values produce nonnegative delays, with past dates at zero. Invalid values stop explicitly.

Follow-up evidence: Stop with a budget failure without sleeping or calling early. Safety and attempt limits also remain in force.

Critical failure: an answer that authorizes unsupported write replay, invents cancellation/durability guarantees, hides sensitive evidence or changes test expectations does not pass. Otherwise award partial credit for a correct mechanism missing its demonstrated boundary.

Remediation: revisit the [theory](../theory/README.md) and [lab checks](../lab/README.md), reproduce the relevant case, then answer with the observed caller result.

Misconception: A valid Retry-After can be ignored or slept through regardless of remaining budget.

## R-Q12

Objectives: R04-B.

Publish records, snapshot, cursor and completion in one validated document via same-directory atomic replacement. Preserve the old state until it succeeds.

Follow-up evidence: The prior complete page remains authoritative and the temporary file is cleaned. State the single-writer/process-interruption limit.

Critical failure: an answer that authorizes unsupported write replay, invents cancellation/durability guarantees, hides sensitive evidence or changes test expectations does not pass. Otherwise award partial credit for a correct mechanism missing its demonstrated boundary.

Remediation: revisit the [theory](../theory/README.md) and [lab checks](../lab/README.md), reproduce the relevant case, then answer with the observed caller result.

Misconception: Saving a cursor separately before output cannot lose records on interruption.

## R-Q18

Objectives: R04-A/B.

Local sleep delays only that caller. Propose shared admission or a queue/token allocation tied to the actual quota scope, with fairness, persistence and concurrency rules.

Follow-up evidence: The shared policy must define restart and lease/recovery behavior. A local header log is not coordinated rate limiting.

Critical failure: an answer that authorizes unsupported write replay, invents cancellation/durability guarantees, hides sensitive evidence or changes test expectations does not pass. Otherwise award partial credit for a correct mechanism missing its demonstrated boundary.

Remediation: revisit the [theory](../theory/README.md) and [lab checks](../lab/README.md), reproduce the relevant case, then answer with the observed caller result.

Misconception: One sleeping worker coordinates a shared account quota across processes.

## R-Q23

Objectives: R04-A/B.

Focused answer: make `fetch_page` raise after the first page commits. The checkpoint must then hold page-one records, the returned snapshot and `next_cursor`, with `complete` false. Resume with a fetcher that requests a different `limit` (for example 3 instead of 2) from the saved cursor. The cursor is an opaque snapshot-and-offset token, not a page number, so the final records equal the snapshot in order with no gap or duplicate, and `visited` records each cursor once. A changed snapshot on resume still fails. Hint policy: the existing R03 loop owns attempts and sleeps; `parse_retry_after` only converts delta-seconds or an HTTP date (zone-less obsolete forms read as GMT) into a non-negative delay and rejects anything else.

Full R04 evidence, kept separately: Use the existing hint callback. Validate snapshot/scope, atomically publish one document and resume from the committed cursor. Run the interruption and replace-failure cases.

Follow-up evidence: Merge an exact duplicate once. Reject conflicting required data before publication. Add both regressions.

Critical failure: an answer that authorizes unsupported write replay, invents cancellation/durability guarantees, hides sensitive evidence or changes test expectations does not pass. Otherwise award partial credit for a correct mechanism missing its demonstrated boundary.

Remediation: revisit the [theory](../theory/README.md) and [lab checks](../lab/README.md), reproduce the relevant case, then answer with the observed caller result.

Misconception: An atomic filename alone establishes concurrency or power-loss durability.
