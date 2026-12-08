# Session answer key

Score each answer 0 for wrong/unsupported, 1 for partial, or 2 for a correct mechanism tied to evidence and a stated limit. This is session feedback, not a calibrated whole-course readiness result.

## D-Q01

An image is the reusable template. Run creates a process instance managed by the engine after obtaining image content from a registry/cache. The process can exit successfully while its stopped container remains. On this Desktop setup Linux containers run in a Linux VM. Inspect logs and exit state, not only the running list.

Remediation: Run a normal exiting process and compare its logs/exit status with the running and all-container lists. Revisit [the mechanism](../theory/README.md#follow-the-engine-and-process-lifecycle).

## D-Q02

Host 9000 forwards to the server on container 8000. Listening on the container interface is separate from host publication. The bind-mounted file belongs to the host. The process reads it at the mount destination. Removing the container does not delete host source.

Remediation: Draw both sides of 9000:8000, then identify the mounted host path and container destination. Revisit [the mechanism](../theory/README.md#trace-the-host-request-to-the-server).

## D-Q09

Use ps -a/logs/exit status for the finished process, inspect stopped-name ownership for the name conflict, and identify the host listener for the port conflict. A successful exit, allocated name and occupied port are separate states. Preserve unrelated listeners and select a different mapping.

Remediation: Retain one error for each failure boundary and identify the name/port owner before choosing a repair. Revisit [the mechanism](../theory/README.md#diagnose-before-restarting).

## D-Q15

A bind mount exposes host files and convenient edits but depends on that workstation layout. A built image packages selected inputs for new instances but needs rebuild/recreation for copied-code changes. Process imports can still need reload in either development workflow. Neither approach supplies secret management or immutable provenance by itself.

Remediation: Compare a live host fact edit with a copied-code image change and state what must restart or rebuild. Revisit [the mechanism](../theory/README.md#mount-the-code-and-facts-for-development).

## D-Q16

The tests establish a narrow validation contract. Authentication/authorization, TLS/reverse proxy, timeouts, concurrency, request hardening and operational controls remain. The Python HTTP teaching server is not a production service. Keep the exercise local and separate verified behavior from proposed controls.

Remediation: Separate the passing JSON contract from the missing internet-facing service controls. Revisit [the mechanism](../theory/README.md#trace-one-question-through-validation-and-matching).

## D-Q21

Validate byte size before decoding, validate the object/string contract, then count decoded question code points for the declared character limit. Keep unknown fields permitted. Use ensure_ascii=False when constructing the multibyte UTF-8 fixture and calculate actual encoded body length. This is a proposed extension. Do not confuse character and transport-byte limits.

Remediation: Add valid boundary JSON objects and a multibyte fixture before implementing the proposed length extension. Revisit [the mechanism](../theory/README.md#trace-one-question-through-validation-and-matching).
