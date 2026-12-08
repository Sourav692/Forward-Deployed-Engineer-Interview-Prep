# R04: session interview practice

These are authored practice questions, not attributed employer questions. Attempt them after the independent lab. Keep the key closed. Timeboxes are provisional. Retain evidence and record any hints or reference exposure.

## R-Q05: Mechanism

Objectives: R04-A. Proposed timebox: 3 minutes.

Interpret missing Retry-After, integer seconds, a future HTTP date and a past date. Explain which clock serves each decision.

Given evidence: Use wall time for the date and monotonic elapsed time for the budget.

Constraints: use the declared course contract and fictional fixtures. Keep behavior expectations unchanged. State assumptions where the evidence is insufficient.

Follow-up: A valid two-second hint arrives with one second left.

Submission: retain your explanation, relevant trace and regression or design evidence.

## R-Q12: Debugging

Objectives: R04-B. Proposed timebox: 5 minutes.

The collector advances next_cursor before saving records. A crash follows. Diagnose the lost-output risk and repair the publication boundary.

Given evidence: Records and cursor currently live in two independent files.

Constraints: use the declared course contract and fictional fixtures. Keep behavior expectations unchanged. State assumptions where the evidence is insufficient.

Follow-up: Atomic replacement fails before publication.

Submission: retain your explanation, relevant trace and regression or design evidence.

## R-Q18: Tradeoff/design

Objectives: R04-A/B. Proposed timebox: 4 minutes.

Ten workers share one service credential. Each sleeps independently after 429. Explain the remaining coordination problem and a possible design.

Given evidence: Quota/reset headers are service-defined. The core client is synchronous.

Constraints: use the declared course contract and fictional fixtures. Keep behavior expectations unchanged. State assumptions where the evidence is insufficient.

Follow-up: One worker restarts and loses local wait state.

Submission: retain your explanation, relevant trace and regression or design evidence.

## R-Q23: Short coding

Objectives: R04-A/B. Proposed timebox: 8 minutes.

Start from your completed R04 collector. Add a regression that interrupts after page one, resumes with a changed page size, and verifies saved records/cursor stay consistent. Explain the existing seconds/date hint policy.

Given evidence: Use starter/exercise.py and unchanged fixtures/tests. No extra retry loop.

Constraints: use the declared course contract and fictional fixtures. Keep behavior expectations unchanged. State assumptions where the evidence is insufficient.

Follow-up: Repeat an identical ID, then repeat it with changed required content.

Submission: retain your explanation, relevant trace and regression or design evidence.
