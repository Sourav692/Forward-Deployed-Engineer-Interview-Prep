# Messy Data Ingestion: separate mock reviewer key

Keep this out of the independent candidate's reading set. Use the [rubric](../rubric.md) and record actual evidence. These expected fixture outcomes and authored score anchors are not learner results.

## Mechanism evidence

For variant A, use I-Q05 and I-Q06 and their separate session keys. For variant B, use I-Q02 and I-Q08. Require the candidate to trace the actual case, answer one changed follow-up, and state a limit. A memorised definition without application earns partial credit at most.

## Debugging variants

A: The body-only grouping emits one row instead of two and loses ACL, revision, provenance, timestamps and policy metadata. Emit chunks for each validated scoped document. Equal text is insufficient identity evidence.

B: Tenant equality still does not establish ACL equality. Preserve both documents and their distinct ACL memberships. Row count, exact inherited fields and input immutability must all pass.

The repair must pass the selected candidate probe. Compare original and repaired evidence. A green configuration/count check alone does not establish every critical invariant. Use retained capstone evidence at the candidate commit and require reassessment when absent. The reference is [code-review/solution/repair.py](../code-review/solution/repair.py). Do not copy it into a submitted independent attempt.

## Changed requirement

Deep-copy the source record. Map only the approved text and access aliases. A requires a nonempty list of nonblank principal strings. B splits the declared pipe delimiter, trims each principal, and rejects empty members. Canonicalise ACL order/multiplicity. If both old/new aliases exist, require exact text equality and equivalent ACL membership. Remove consumed aliases and preserve every other field, including tenant, source location and operational timestamps. Reject missing/conflicting access instead of defaulting public. The checker carries the result through the explicit earlier identity/chunk checkpoint. This adapter does not replace complete canonical validation, reconcile a run, or enforce downstream authorisation.

The [separate implementation](../changed-requirement/solution/exercise.py) is reviewer material. Both variants need original-valid, changed-valid, invalid/conflict and source-immutability checks. Preserve original expectations. No points are awarded by the checker itself.

## Defence and production

A complete two-minute walkthrough follows the request/data path, names a demonstrated failure, cites a test, and states a limit. Ask two project-specific [production questions](../production-discussion.md). Award up to five points per supported decision: name the control, compare an alternative, explain a cost/failure mode, and name a verification step. A list of tools without these connections does not earn full credit.

Use the production discussion's four concrete areas as reviewer anchors. Delivery needs a versioned/reviewed artefact and rollback/replay boundary. Security needs a tested access/secret boundary. Monitoring needs observable state and a useful response. Scale needs concurrency/state assumptions. Treat them as proposals until implemented and tested. Do not infer internet hardening, durable idempotency, authorisation enforcement, backup recovery, or distributed transaction guarantees from these local projects.

## Result and remediation

Apply the four dimension floors, total and every critical check independently. Record help/exposure, actual minutes, commands, diff and evidence paths. An incomplete or exposed attempt remains incomplete/practice evidence. Use the [objective map](../remediation.md) and [diagnostic template](../diagnostic-template.md) for another exercise. An agent reference run never supplies a learner score.
