# D03 session answer key

Keep this closed during the attempt. For each prompt, score 0 for an incorrect or unsupported answer, 1 for a partial mechanism, and 2 for an accurate answer tied to evidence and a stated limit. This is session feedback, not the final course readiness rubric.

## D-Q05

Host loopback reaches the API published port. The API uses bridge aliases and internal dependency ports. Each localhost belongs to its own namespace. Inspect DNS and network membership before changing credentials.

Follow-up: change one assumption in the prompt and explain whether the same conclusion still holds. Remediation: revisit the mechanism in the theory and rerun the related independent check.

## D-Q06

The host owns the mounted file, PostgreSQL owns data on its separately surviving volume, and this pilot permits Redis memory loss. Reattach the same named volume and wait for readiness before comparing rows.

Follow-up: change one assumption in the prompt and explain whether the same conclusion still holds. Remediation: revisit the mechanism in the theory and rerun the related independent check.

## D-Q12

Collect the document endpoint, cache-hit flag, key, TTL, and history. The source changed while a derived entry remained valid under its TTL. Cache invalidation is separate from mount visibility.

Follow-up: change one assumption in the prompt and explain whether the same conclusion still holds. Remediation: revisit the mechanism in the theory and rerun the related independent check.

## D-Q18

TTL bounds staleness but allows old answers until expiry. A document-revision key separates entries by source revision, with a policy for eviction and old entries. Do not describe either choice as a benchmark without measurement.

Follow-up: change one assumption in the prompt and explain whether the same conclusion still holds. Remediation: revisit the mechanism in the theory and rerun the related independent check.

## D-Q19

A live volume is not a backup. Discuss restore tests, independent copies, migrations, credentials, and recovery objectives. Keep observed local persistence separate from proposed production controls.

Follow-up: change one assumption in the prompt and explain whether the same conclusion still holds. Remediation: revisit the mechanism in the theory and rerun the related independent check.

## D-Q23

Read explicit host overrides with stable alias defaults and prove both choices with the existing tests. Inspect runtime UID and path/mount permissions. Use a prepared writable path, not root execution as a generic repair.

Follow-up: change one assumption in the prompt and explain whether the same conclusion still holds. Remediation: revisit the mechanism in the theory and rerun the related independent check.
