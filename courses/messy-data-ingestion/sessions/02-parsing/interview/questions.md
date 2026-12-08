# I02: interview practice

These authored cards are not attributed employer questions. Keep the key closed during an attempt. Timeboxes are provisional. Retain explanation and supporting evidence, and record reference/help exposure.

## I-Q02: Mechanism

Objectives: I02-A. Proposed timebox: 3 minutes.

Explain the first quoted CSV ticket spanning physical lines 2 through 4 and the next logical row starting at line 5.

Given evidence: A blank physical line is at line 9. The short logical row starts at line 10.

Constraints: use the declared fictional source contracts. State missing evidence instead of guessing. Preserve tests and original fixtures.

Follow-up: The quoted field contains an empty physical line.

Submission: retain your explanation, relevant trace and regression/design evidence.

## I-Q03: Mechanism

Objectives: I02-A/B. Proposed timebox: 3 minutes.

Explain what lazy reader iteration bounds and what it does not.

Given evidence: JSONL buffers one physical line, CSV a logical row, and text a full document.

Constraints: use the declared fictional source contracts. State missing evidence instead of guessing. Preserve tests and original fixtures.

Follow-up: The downstream near-duplicate review holds every accepted revision.

Submission: retain your explanation, relevant trace and regression/design evidence.

## I-Q10: Debugging

Objectives: I02-B. Proposed timebox: 5 minutes.

A JSONL parser skips blank lines and returns parse errors inside valid record dictionaries. Another parser continues after a broken CSV quote by splitting lines. Diagnose both.

Given evidence: The quote failure follows two known records. The JSONL boundaries remain trustworthy.

Constraints: use the declared fictional source contracts. State missing evidence instead of guessing. Preserve tests and original fixtures.

Follow-up: A file becomes unreadable after one yielded object.

Submission: retain your explanation, relevant trace and regression/design evidence.

## I-Q16: Tradeoff/design

Objectives: I02-A/B. Proposed timebox: 4 minutes.

Choose record-level versus file-level recovery for invalid encoding, malformed JSON and damaged CSV quoting.

Given evidence: No replacement-character policy for canonical text has been approved.

Constraints: use the declared fictional source contracts. State missing evidence instead of guessing. Preserve tests and original fixtures.

Follow-up: A single UTF-8 sequence crosses the decoder block boundary.

Submission: retain your explanation, relevant trace and regression/design evidence.
