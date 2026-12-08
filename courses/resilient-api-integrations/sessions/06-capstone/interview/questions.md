# R06: session interview practice

These are authored practice questions, not attributed employer questions. Attempt them after the independent lab. Keep the key closed. Timeboxes are provisional. Retain evidence and record any hints or reference exposure.

## R-Q08: Mechanism

Objectives: R06-A. Proposed timebox: 3 minutes.

Explain the complete request path from caller through the retry owner to validation, final errors and diagnostics.

Given evidence: The sender does not retry or raise for status before policy classification.

Constraints: use the declared course contract and fictional fixtures. Keep behavior expectations unchanged. State assumptions where the evidence is insufficient.

Follow-up: The response completes after validation has used the remaining time.

Submission: retain your explanation, relevant trace and regression or design evidence.

## R-Q14: Debugging

Objectives: R06-B. Proposed timebox: 5 minutes.

Run the unfamiliar retry wrapper probe and identify its call-count and elapsed-budget defect. Retain a failing regression before repair.

Given evidence: Use interview/code-review/nested_retries.py and probe.py.

Constraints: use the declared course contract and fictional fixtures. Keep behavior expectations unchanged. State assumptions where the evidence is insufficient.

Follow-up: The inner policy already has three attempts and a 1.3-second budget.

Submission: retain your explanation, relevant trace and regression or design evidence.

## R-Q20: Tradeoff/design

Objectives: R06-A/B. Proposed timebox: 4 minutes.

The provider renames id to ticket_id and changes page size. Choose a compatibility boundary for existing callers.

Given evidence: The simulator cursor is page-size independent within one immutable snapshot.

Constraints: use the declared course contract and fictional fixtures. Keep behavior expectations unchanged. State assumptions where the evidence is insufficient.

Follow-up: Both id and ticket_id are present but disagree.

Submission: retain your explanation, relevant trace and regression or design evidence.

## R-Q24: Short coding

Objectives: R06-A/B. Proposed timebox: 8 minutes.

Start from your completed R06 client. Add a conflict guard and regression when id and ticket_id disagree in the version-two decoder. Verify the same canonical boundary serves a single read and a page item. Retain the full capstone evidence separately.

Given evidence: Use explicit reviewed earlier checkpoints. Do not import this session solution.

Constraints: use the declared course contract and fictional fixtures. Keep behavior expectations unchanged. State assumptions where the evidence is insufficient.

Follow-up: Reduce the collection budget and fail after its first committed page.

Submission: retain your explanation, relevant trace and regression or design evidence.
