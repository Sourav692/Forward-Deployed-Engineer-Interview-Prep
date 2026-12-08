# R05: session interview practice

These are authored practice questions, not attributed employer questions. Attempt them after the independent lab. Keep the key closed. Timeboxes are provisional. Retain evidence and record any hints or reference exposure.

## R-Q06: Mechanism

Objectives: R05-A. Proposed timebox: 3 minutes.

Explain the supported key behavior after a post-commit timeout. State scope, payload equality and retained-result requirements.

Given evidence: The toy service scopes by principal, method and route.

Constraints: use the declared course contract and fictional fixtures. Keep behavior expectations unchanged. State assumptions where the evidence is insufficient.

Follow-up: The service process restarts before retry.

Submission: retain your explanation, relevant trace and regression or design evidence.

## R-Q07: Mechanism

Objectives: R05-B. Proposed timebox: 3 minutes.

A 503 then 200 read produces two calls. Specify attempt/final events and separate request/retry/operation counters.

Given evidence: Use route templates and a non-secret request ID.

Constraints: use the declared course contract and fictional fixtures. Keep behavior expectations unchanged. State assumptions where the evidence is insufficient.

Follow-up: The 200 has invalid required data.

Submission: retain your explanation, relevant trace and regression or design evidence.

## R-Q13: Debugging

Objectives: R05-A/B. Proposed timebox: 5 minutes.

A wrapper generates a fresh key for each retry and logs its raw request dictionary. Identify two independent failures and evidence checks.

Given evidence: The first request commits before the response is lost. The dictionary contains token/title sentinels.

Constraints: use the declared course contract and fictional fixtures. Keep behavior expectations unchanged. State assumptions where the evidence is insufficient.

Follow-up: The key remains fixed but payload changes.

Submission: retain your explanation, relevant trace and regression or design evidence.

## R-Q19: Tradeoff/design

Objectives: R05-A/B. Proposed timebox: 4 minutes.

Choose how the business caller handles an unsupported uncertain write. Explain a reconciliation design and diagnostics without claiming the toy service implements it.

Given evidence: No supported key contract exists. A read timeout followed the first write.

Constraints: use the declared course contract and fictional fixtures. Keep behavior expectations unchanged. State assumptions where the evidence is insufficient.

Follow-up: The provider later adds operation receipts.

Submission: retain your explanation, relevant trace and regression or design evidence.
