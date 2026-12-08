# R01: separate answer key

Use after attempting the prompts. Give 0 for an incorrect/unsupported answer, 1 for a partial mechanism and 2 for an accurate explanation tied to evidence and a stated limit. This is session feedback, not a course readiness rubric.

## R-Q01

Objectives: R01-A.

Use the documented auth detail to distinguish renewal from replacement. A 403 needs permission/account-scope repair and does not enter transient retries.

Follow-up evidence: An invalid token may require replacement or configuration repair rather than renewal. Status alone cannot determine expiry.

Critical failure: an answer that authorizes unsupported write replay, invents cancellation/durability guarantees, hides sensitive evidence or changes test expectations does not pass. Otherwise award partial credit for a correct mechanism missing its demonstrated boundary.

Remediation: revisit the [theory](../theory/README.md) and [lab checks](../lab/README.md), reproduce the relevant case, then answer with the observed caller result.

Misconception: Every 401 means an expired token, and 403 can be fixed by transient retries.

## R-Q09

Objectives: R01-A/B.

The response was lost after commit. Stop with an uncertain-write outcome and propose a documented receipt/business-ID reconciliation interface. Add a one-call regression.

Follow-up evidence: Return a successful first write. Replay safety gates another attempt, not permission for the original operation.

Critical failure: an answer that authorizes unsupported write replay, invents cancellation/durability guarantees, hides sensitive evidence or changes test expectations does not pass. Otherwise award partial credit for a correct mechanism missing its demonstrated boundary.

Remediation: revisit the [theory](../theory/README.md) and [lab checks](../lab/README.md), reproduce the relevant case, then answer with the observed caller result.

Misconception: A read timeout proves the server did not create the ticket.

## R-Q15

Objectives: R01-A.

Keep the selected policy explicit and stop excluded connection errors until evidence establishes a transient cause. A provider-specific policy can include another failure with safety/budgets/tests.

Follow-up evidence: Repeated calls cannot repair a fixed trust/configuration problem. Diagnose the cause rather than assuming transience.

Critical failure: an answer that authorizes unsupported write replay, invents cancellation/durability guarantees, hides sensitive evidence or changes test expectations does not pass. Otherwise award partial credit for a correct mechanism missing its demonstrated boundary.

Remediation: revisit the [theory](../theory/README.md) and [lab checks](../lab/README.md), reproduce the relevant case, then answer with the observed caller result.

Misconception: All connection failures are transient, including certificate misconfiguration.

## R-Q21

Objectives: R01-A/B.

GET 429 may honor a hint. Unsupported transient POST/read timeout returns reconcile/UnsafeWrite. Invalid JSON returns reject_response/LegacyBadResponse. Verify the behavior suite.

Follow-up evidence: Replay-safe POST becomes eligible, still subject to the later retry owner and hint/budget guards.

Critical failure: an answer that authorizes unsupported write replay, invents cancellation/durability guarantees, hides sensitive evidence or changes test expectations does not pass. Otherwise award partial credit for a correct mechanism missing its demonstrated boundary.

Remediation: revisit the [theory](../theory/README.md) and [lab checks](../lab/README.md), reproduce the relevant case, then answer with the observed caller result.

Misconception: A classifier should sleep or send requests to determine the next action.
