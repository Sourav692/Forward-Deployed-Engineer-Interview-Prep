# D03 session answer key

Keep this closed during the attempt. For each prompt, score 0 for an incorrect or unsupported answer, 1 for a partial mechanism, and 2 for an accurate answer tied to evidence and a stated limit. This is session feedback, not the final course readiness rubric.

## D-Q05

Host loopback reaches the API published port. The API uses bridge aliases and internal dependency ports. Each localhost belongs to its own namespace. Inspect DNS and network membership before changing credentials.

Transfer evidence: The host URL changes to port 18813. The API still uses day3-postgres:5432. Use the helper's --port 18813 consistently for start/verify and host probes.

Remediation: Trace callers and published versus internal ports in the theory.

Misconception: localhost names the database from every container namespace.

## D-Q06

The host owns the mounted file, PostgreSQL owns data on its separately surviving volume, and this pilot permits Redis memory loss. Reattach the same named volume and wait for readiness before comparing rows.

Transfer evidence: Verify mounted facts and committed database rows after readiness. API recreation does not establish Redis persistence. Cache memory belongs to the separate Redis process.

Remediation: Repeat the mount/history observations and name the owner of each state.

Misconception: Container replacement removes every kind of attached or external state.

## D-Q12

Collect the document endpoint, cache-hit flag, key, TTL, and history. The source changed while a derived entry remained valid under its TTL. Cache invalidation is separate from mount visibility.

Transfer evidence: Check /documents, the actual host path and mount destination, then the new question’s cache-hit flag. Do not assume all stale results are cache hits.

Remediation: Inspect source visibility before changing TTL or restarting.

Misconception: Every stale answer proves the mount failed, even when the source endpoint is current.

## D-Q18

TTL bounds staleness but allows old answers until expiry. A document-revision key separates entries by source revision, with a policy for eviction and old entries. Do not describe either choice as a benchmark without measurement.

Transfer evidence: Both paths must use the same current revision identifier and question normalization. Discuss how the revision is obtained and old entries expire. This is a proposed extension.

Remediation: Draw the source-revision-to-key path. The lab does not implement it.

Misconception: A TTL instantly invalidates every old answer after a source edit.

## D-Q19

A live volume is not a backup. Discuss restore tests, independent copies, migrations, credentials, and recovery objectives. Keep observed local persistence separate from proposed production controls.

Transfer evidence: The pilot established container-replacement persistence on one volume. It established no recovery from host or volume loss. Independent backups and a restore test are needed.

Remediation: Separate the observed failure boundary from a proposed recovery design.

Misconception: A persistent volume proves backup recovery after host or volume loss.

## D-Q23

Read explicit host overrides with stable alias defaults and prove both choices with the existing tests. Inspect runtime UID and path/mount permissions. Use a prepared writable path, not root execution as a generic repair.

Transfer evidence: Return postgres=review-db and redis=day3-redis. Add a focused starter test for a single override. Creating review-db as a resolvable runtime alias is a separate deployment step.

Remediation: Test one override at a time, then explain non-root writable-path ownership.

Misconception: A hostname override also creates a matching network alias and grants write permission.
