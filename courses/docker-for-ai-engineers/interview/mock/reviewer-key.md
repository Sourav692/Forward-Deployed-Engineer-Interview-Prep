# Docker: separate mock reviewer key

Keep this out of the independent candidate's reading set. Use the [rubric](../rubric.md) and record actual evidence. These expected fixture outcomes and authored score anchors are not learner results.

## Mechanism evidence

For variant A, use D-Q05 and D-Q07 and their separate session keys. For variant B, use D-Q03 and D-Q08. Require the candidate to trace the actual case, answer one changed follow-up, and state a limit. A memorised definition without application earns partial credit at most.

## Debugging variants

A: The planted A model fails database_route, cache_route and readiness_probe. Use postgres:5432 and redis:6379 inside the project network. /health is a process check. The task contract requires /ready for dependency readiness.

B: The planted B model fails readiness_probe, external_history and database_mount. Restore /ready, external ownership and /var/lib/postgresql/data. Do not delete or reinitialise history to make configuration checks pass.

The repair must pass the selected candidate probe. Compare original and repaired evidence. A green configuration/count check alone does not establish every critical invariant. Use retained capstone evidence at the candidate commit and require reassessment when absent. The reference is [code-review/solution/compose.yaml](../code-review/solution/compose.yaml). Do not copy it into a submitted independent attempt.

## Changed requirement

Use a deep copy of the supplied healthy model. Variant A changes only API publication to 127.0.0.1:18818:8000 and the named external volume reference. Variant B removes API ports entirely and changes that reference. Keep unknown labels, dependency health conditions, internal routes, user, mounts and probes. Reject boolean/noninteger/privileged/out-of-range ports and ambiguous volume ownership. Compose validation establishes configuration syntax and interpolation, not live reachability or persistence. The future proxy, replica routing and production deployment remain proposals.

The [separate implementation](../changed-requirement/solution/exercise.py) is reviewer material. Both variants need original-valid, changed-valid, invalid/conflict and source-immutability checks. Preserve original expectations. No points are awarded by the checker itself.

## Defence and production

A complete two-minute walkthrough follows the request/data path, names a demonstrated failure, cites a test, and states a limit. Ask two project-specific [production questions](../production-discussion.md). Award up to five points per supported decision: name the control, compare an alternative, explain a cost/failure mode, and name a verification step. A list of tools without these connections does not earn full credit.

Use the production discussion's four concrete areas as reviewer anchors. Delivery needs a versioned/reviewed artefact and rollback/replay boundary. Security needs a tested access/secret boundary. Monitoring needs observable state and a useful response. Scale needs concurrency/state assumptions. Treat them as proposals until implemented and tested. Do not infer internet hardening, durable idempotency, authorisation enforcement, backup recovery, or distributed transaction guarantees from these local projects.

## Result and remediation

Apply the four dimension floors, total and every critical check independently. Record help/exposure, actual minutes, commands, diff and evidence paths. An incomplete or exposed attempt remains incomplete/practice evidence. Use the [objective map](../remediation.md) and [diagnostic template](../diagnostic-template.md) for another exercise. An agent reference run never supplies a learner score.
