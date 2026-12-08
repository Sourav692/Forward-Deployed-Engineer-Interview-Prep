# Session answer key

Score each answer 0 for wrong/unsupported, 1 for partial, or 2 for a correct mechanism tied to evidence and a stated limit. This is session feedback, not a calibrated whole-course readiness result.

## D-Q07

Compose creates a project network with service names. API uses postgres/internal5432 and injected credentials. Host/project interpolation resolves YAML. Env_file injects container values. Doubled dollars defer a shell expansion. The external volume owns data independently. service_healthy orders startup using the declared probe, not continuous recovery.

Remediation: Trace one value through interpolation and env_file, then inspect service DNS and the doubled-dollar probe. Revisit [the mechanism](../theory/README.md#separate-interpolation-from-service-environment).

Misconception: env_file and host-side Compose interpolation are the same configuration layer.

Follow-up evidence: Compose leaves the dollar for the container shell to expand using its environment. Host-side substitution is a separate boundary.

## D-Q08

The identifiable connection is observed before stopping. The request fits the six-second server grace and ten-second container stop allowance, completes history and closes its connection. Verify response, rows, active connections, log and exit separately. Longer work may be cancelled and forced kills cannot rely on Python finally running.

Remediation: Compare response, committed row count, named active connections, cleanup log and process exit as separate observations. Revisit [the mechanism](../theory/README.md#follow-one-request-through-graceful-stop).

Misconception: A stop signal guarantees every long request commits and every finally block runs.

Follow-up evidence: No universal success. Observe response/disconnect, transaction state, connection cleanup and exit independently. Forced termination cannot rely on Python cleanup.

## D-Q13

Check service names/environment, exact external volume existence/ownership, health probe HTTP status/history, and credentials in the initialized cluster. Restore Compose names/probe/volume. Init variables do not rotate a database password. Use a deliberate role change or separate lab data. Do not delete history as a generic fix.

Remediation: Restore one YAML/env defect at a time and retain config, DNS, probe or authentication evidence for that boundary. Revisit [the mechanism](../theory/README.md#diagnose-configuration-failures-from-their-boundaries).

Misconception: Changing init environment variables rotates an existing database password.

Follow-up evidence: No. Inspect role/credential state and use an authorised rotation path or separate disposable fixture. Preserve existing history.

## D-Q14

For the constrained process combine configured memory, allocation log, resource observation, OOMKilled and exit status. 137 alone is not proof of OOM. For the API compare dependency probes and readiness with basic HTTP liveness, restore Redis, and observe recovery. These are separate failure boundaries.

Remediation: Pair memory limit/log/OOM state with the exit status, and separately restore Redis to verify readiness recovery. Revisit [the mechanism](../theory/README.md#diagnose-a-resource-constrained-process).

Misconception: Exit 137 alone proves the kernel killed the process for memory exhaustion.

Follow-up evidence: The exit status alone does not establish memory exhaustion. Combine configured limits, logs, resource evidence and engine state.

## D-Q20

Restart policy handles eligible exits, not arbitrary unhealthy running processes or dependency repair. Startup conditions are not continuous recovery. A fixed host port prevents two replicas binding it. Propose internal replicas behind a proxy plus readiness routing. Add backup/restore, secrets, image provenance and monitoring as proposals, not completed deployments.

Remediation: Trace restart versus recreation and the fixed host-port constraint before proposing a recovery/scaling architecture. Revisit [the mechanism](../theory/README.md#recreate-services-without-deleting-their-data).

Misconception: A restart policy repairs unhealthy dependencies and a scale flag supplies a proxy.

Follow-up evidence: Readiness routing, connection limits/pooling, migrations, shared state, resources, secrets, monitoring and recovery still need decisions and tests.

## D-Q24

Use correct service host, both healthy conditions and readiness path. Reject booleans/strings/nonfinite/out-of-range delays. For a longer request observe cancellation/disconnect or failure, transaction outcome, closed connection and logs. Do not require universal success. A test must distinguish bounded successful shutdown from forced termination and avoid replaying an uncertain write blindly.

Remediation: Predict bounded completion versus timeout, then design observations that distinguish rollback/cleanup from a forced kill. Revisit [the mechanism](../theory/README.md#follow-one-request-through-graceful-stop).

Misconception: A long request must always succeed during stop, regardless of the grace budget.

Follow-up evidence: Reject booleans explicitly even though bool is an int subclass in Python. Keep finite/type/range checks and shutdown outcome evidence separate.
