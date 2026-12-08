# Resilient API Integrations: separate mock reviewer key

Keep this out of the independent candidate's reading set. Use the [rubric](../rubric.md) and record actual evidence. These expected fixture outcomes and authored score anchors are not learner results.

## Mechanism evidence

For variant A, use R-Q03 and R-Q06 and their separate session keys. For variant B, use R-Q04 and R-Q05. Require the candidate to trace the actual case, answer one changed follow-up, and state a limit. A memorised definition without application earns partial credit at most.

## Debugging variants

A: The planted wrapper performs six calls in 2.4 simulated seconds. One owner performs three calls in 1.2 seconds and raises RetryExhausted. The fake clock establishes scheduling behaviour, not network cancellation.

B: The planted wrapper repeats the permanent failure: two calls in 0.5 seconds. The repair makes one call in 0.25 seconds and raises PermanentFailure. A budget being available does not make a permanent error retryable.

The repair must pass the selected candidate probe. Compare original and repaired evidence. A green configuration/count check alone does not establish every critical invariant. Use retained capstone evidence at the candidate commit and require reassessment when absent. The reference is [code-review/solution/repair.py](../code-review/solution/repair.py). Do not copy it into a submitted independent attempt.

## Changed requirement

Select exactly the declared envelope/field mapping. Feed the three canonical fields through the reviewed common.ticket validator. Unknown optional fields can be ignored. Missing/wrong-type required fields, invalid status and conflicting old/new identifiers raise LegacyBadResponse with a safe message. The accepted status set remains open/closed. Do not guess another envelope, coerce IDs, retry malformed 200 data, mutate the raw payload or expose it in an error. The new decoder is a boundary exercise. Applying it consistently to single reads and pages is the design follow-up, not a completed whole-client migration.

The [separate implementation](../changed-requirement/solution/exercise.py) is reviewer material. Both variants need original-valid, changed-valid, invalid/conflict and source-immutability checks. Preserve original expectations. No points are awarded by the checker itself.

## Defence and production

A complete two-minute walkthrough follows the request/data path, names a demonstrated failure, cites a test, and states a limit. Ask two project-specific [production questions](../production-discussion.md). Award up to five points per supported decision: name the control, compare an alternative, explain a cost/failure mode, and name a verification step. A list of tools without these connections does not earn full credit.

Use the production discussion's four concrete areas as reviewer anchors. Delivery needs a versioned/reviewed artefact and rollback/replay boundary. Security needs a tested access/secret boundary. Monitoring needs observable state and a useful response. Scale needs concurrency/state assumptions. Treat them as proposals until implemented and tested. Do not infer internet hardening, durable idempotency, authorisation enforcement, backup recovery, or distributed transaction guarantees from these local projects.

## Result and remediation

Apply the four dimension floors, total and every critical check independently. Record help/exposure, actual minutes, commands, diff and evidence paths. An incomplete or exposed attempt remains incomplete/practice evidence. Use the [objective map](../remediation.md) and [diagnostic template](../diagnostic-template.md) for another exercise. An agent reference run never supplies a learner score.
