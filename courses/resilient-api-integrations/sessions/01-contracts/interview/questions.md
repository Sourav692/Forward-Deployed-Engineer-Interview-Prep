# R01: session interview practice

These are authored practice questions, not attributed employer questions. Attempt them after the independent lab. Keep the key closed. Timeboxes are provisional. Retain evidence and record any hints or reference exposure.

## R-Q01: Mechanism

Objectives: R01-A. Proposed timebox: 3 minutes.

A received 401 includes an expired-credential reason. A second trace returns 403. Explain the caller actions and the evidence needed before token renewal.

Given evidence: Use the explicit reason for the 401. The simulator does not implement a renewal flow.

Constraints: use the declared course contract and fictional fixtures. Keep behavior expectations unchanged. State assumptions where the evidence is insufficient.

Follow-up: The 401 reason becomes invalid_token. Does the same repair still follow?

Submission: retain your explanation, relevant trace and regression or design evidence.

## R-Q09: Debugging

Objectives: R01-A/B. Proposed timebox: 5 minutes.

A creation request raises ReadTimeout. The simulator side-effect counter is one. Diagnose why another unsupported POST can duplicate the ticket.

Given evidence: One request was sent. No supported idempotency contract exists.

Constraints: use the declared course contract and fictional fixtures. Keep behavior expectations unchanged. State assumptions where the evidence is insufficient.

Follow-up: The first POST returns 201 within budget. Should it be rejected?

Submission: retain your explanation, relevant trace and regression or design evidence.

## R-Q15: Tradeoff/design

Objectives: R01-A. Proposed timebox: 4 minutes.

An integration sees generic connection errors and 503 responses. Choose a conservative retry classification and explain a justified service-specific alternative.

Given evidence: This course selects connect/read timeouts plus 408/429/502/503/504.

Constraints: use the declared course contract and fictional fixtures. Keep behavior expectations unchanged. State assumptions where the evidence is insufficient.

Follow-up: The connection error comes from a permanent certificate misconfiguration.

Submission: retain your explanation, relevant trace and regression or design evidence.

## R-Q21: Short coding

Objectives: R01-A/B. Proposed timebox: 8 minutes.

Implement the classifier for 429 on GET and POST, read_timeout on an unsupported write, and malformed JSON. Demonstrate the decision table.

Given evidence: Edit starter/exercise.py. No sleeps or service calls in classify.

Constraints: use the declared course contract and fictional fixtures. Keep behavior expectations unchanged. State assumptions where the evidence is insufficient.

Follow-up: Enable declared replay support for the POST.

Submission: retain your explanation, relevant trace and regression or design evidence.
