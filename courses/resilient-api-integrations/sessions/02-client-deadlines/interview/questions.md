# R02: session interview practice

These are authored practice questions, not attributed employer questions. Attempt them after the independent lab. Keep the key closed. Timeboxes are provisional. Retain evidence and record any hints or reference exposure.

## R-Q02: Mechanism

Objectives: R02-A. Proposed timebox: 3 minutes.

A service returns 200 with id/title/status plus an optional extra field. Another response omits title. Explain both caller outcomes.

Given evidence: Unknown optional fields are ignored. Required fields/types remain strict.

Constraints: use the declared course contract and fictional fixtures. Keep behavior expectations unchanged. State assumptions where the evidence is insufficient.

Follow-up: Title changes from a string to a list.

Submission: retain your explanation, relevant trace and regression or design evidence.

## R-Q03: Mechanism

Objectives: R02-B. Proposed timebox: 3 minutes.

Connect/read/write/pool defaults are 2/8/5/2 seconds. The caller has one second left. Explain the four outgoing limits and total-budget guarantee.

Given evidence: The wrapper is synchronous and checks elapsed time after decoding.

Constraints: use the declared course contract and fictional fixtures. Keep behavior expectations unchanged. State assumptions where the evidence is insufficient.

Follow-up: Response data arrives repeatedly with gaps below the read limit.

Submission: retain your explanation, relevant trace and regression or design evidence.

## R-Q10: Debugging

Objectives: R02-A/B. Proposed timebox: 5 minutes.

A wrapper leaks HTTPStatusError with a response body and never closes its HTTP client. Diagnose caller and lifecycle defects.

Given evidence: The raw fragment raises on status before mapping. A context exit leaves is_closed false.

Constraints: use the declared course contract and fictional fixtures. Keep behavior expectations unchanged. State assumptions where the evidence is insufficient.

Follow-up: A successful response has valid JSON but is a list.

Submission: retain your explanation, relevant trace and regression or design evidence.

## R-Q16: Tradeoff/design

Objectives: R02-A. Proposed timebox: 4 minutes.

Choose a client lifetime for a worker making several ticket calls. Compare a reusable client with independent one-off calls.

Given evidence: No performance measurements are supplied.

Constraints: use the declared course contract and fictional fixtures. Keep behavior expectations unchanged. State assumptions where the evidence is insufficient.

Follow-up: The integration becomes a single disposable diagnostic probe.

Submission: retain your explanation, relevant trace and regression or design evidence.
