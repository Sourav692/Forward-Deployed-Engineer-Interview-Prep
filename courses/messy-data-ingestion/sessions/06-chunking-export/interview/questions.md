# I06: interview practice

These authored cards are not attributed employer questions. Keep the key closed during an attempt. Timeboxes are provisional. Retain explanation and supporting evidence, and record reference/help exposure.

## I-Q08: Mechanism

Objectives: I06-A. Proposed timebox: 3 minutes.

Explain which fields a chunk inherits and how its identity differs from parent content identity.

Given evidence: The core retains revision, timestamps, source URI/location, tenant and ACL.

Constraints: use the declared fictional source contracts. State missing evidence instead of guessing. Preserve tests and original fixtures.

Follow-up: Only ingestion time changes.

Submission: retain your explanation, relevant trace and regression/design evidence.

## I-Q14: Debugging

Objectives: I06-B. Proposed timebox: 5 minutes.

Reproduce the unfamiliar exporter probe, then diagnose its scope and metadata failures.

Given evidence: Use interview/code-review/bad_export.py. Alpha and beta have identical body text and different ACLs.

Constraints: use the declared fictional source contracts. State missing evidence instead of guessing. Preserve tests and original fixtures.

Follow-up: The exporter starts producing two rows but still uses empty ACL defaults.

Submission: retain your explanation, relevant trace and regression/design evidence.

## I-Q20: Tradeoff/design

Objectives: I06-A/B. Proposed timebox: 4 minutes.

Choose an index handoff after chunk size or source revision changes. State what the snapshot exporter can prove.

Given evidence: Core output retains revision history and does not contact an index.

Constraints: use the declared fictional source contracts. State missing evidence instead of guessing. Preserve tests and original fixtures.

Follow-up: The next export omits a record but is explicitly partial.

Submission: retain your explanation, relevant trace and regression/design evidence.

## I-Q24: Short coding

Objectives: I06-A/B. Proposed timebox: 8 minutes.

Start from your completed I06 CLI/chunker. Add a regression proving a changed size/overlap policy produces distinct chunk IDs while retaining access/provenance fields. Retain full CLI acceptance and source-mapping evidence separately.

Given evidence: Keep earlier checkpoints explicit. Retain original failures, tests and raw inputs.

Constraints: use the declared fictional source contracts. State missing evidence instead of guessing. Preserve tests and original fixtures.

Follow-up: Publication fails after two files, and a later retry uses a new ingestion time.

Submission: retain your explanation, relevant trace and regression/design evidence.
