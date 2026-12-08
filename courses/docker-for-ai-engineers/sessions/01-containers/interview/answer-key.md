# Session answer key

Score each answer 0 for wrong/unsupported, 1 for partial, or 2 for a correct mechanism tied to evidence and a stated limit. This is session feedback, not a calibrated whole-course readiness result.

## D-Q01

An image is the reusable template. Run creates a process instance managed by the engine after obtaining image content from a registry/cache. The process can exit successfully while its stopped container remains. On this Desktop setup Linux containers run in a Linux VM. Inspect logs and exit state, not only the running list.

Remediation: Run a normal exiting process and compare its logs/exit status with the running and all-container lists. Revisit [the mechanism](../theory/README.md#follow-the-engine-and-process-lifecycle).

Misconception: A stopped container must have crashed, or no longer exists.

Follow-up evidence: The container is removed after exit under --rm. Retain terminal output and exit status. Do not expect its stopped container entry to remain.

## D-Q02

Host 9000 forwards to the server on container 8000. Listening on the container interface is separate from host publication. The bind-mounted file belongs to the host. The process reads it at the mount destination. Removing the container does not delete host source.

Remediation: Draw both sides of 9000:8000, then identify the mounted host path and container destination. Revisit [the mechanism](../theory/README.md#trace-the-host-request-to-the-server).

Misconception: Host publication changes the port the process listens on inside its container.

Follow-up evidence: Change the host URL to port 9010. The process still listens on container port 8000 and dependencies retain their internal addresses.

## D-Q09

Use ps -a/logs/exit status for the finished process, inspect stopped-name ownership for the name conflict, and identify the host listener for the port conflict. A successful exit, allocated name and occupied port are separate states. Preserve unrelated listeners and select a different mapping.

Remediation: Retain one error for each failure boundary and identify the name/port owner before choosing a repair. Revisit [the mechanism](../theory/README.md#diagnose-before-restarting).

Misconception: A missing running-list entry, allocated name, and busy port have one cause.

Follow-up evidence: Find the separate host listener and preserve unrelated services. Name ownership and host-port ownership are independent.

## D-Q15

A bind mount exposes host files and convenient edits but depends on that workstation layout. A built image packages selected inputs for new instances but needs rebuild/recreation for copied-code changes. Process imports can still need reload in either development workflow. Neither approach supplies secret management or immutable provenance by itself.

Remediation: Compare a live host fact edit with a copied-code image change and state what must restart or rebuild. Revisit [the mechanism](../theory/README.md#mount-the-code-and-facts-for-development).

Misconception: A bind mount makes a deployment reproducible across machines without its host files.

Follow-up evidence: The running process can retain imported code. A visible file edit does not force reload. Use the documented restart/reload workflow.

## D-Q16

The tests establish a narrow validation contract. Authentication/authorization, TLS/reverse proxy, timeouts, concurrency, request hardening and operational controls remain. The Python HTTP teaching server is not a production service. Keep the exercise local and separate verified behavior from proposed controls.

Remediation: Separate the passing JSON contract from the missing internet-facing service controls. Revisit [the mechanism](../theory/README.md#trace-one-question-through-validation-and-matching).

Misconception: Passing local JSON validation establishes internet-facing service safety.

Follow-up evidence: Authentication, authorisation, request limits, timeouts, concurrency and operational controls still need explicit designs and tests.

## D-Q21

Validate byte size before decoding, validate the object/string contract, then count decoded question code points for the declared character limit. Keep unknown fields permitted. Use ensure_ascii=False when constructing the multibyte UTF-8 fixture and calculate actual encoded body length. This is a proposed extension. Do not confuse character and transport-byte limits.

Remediation: Add valid boundary JSON objects and a multibyte fixture before implementing the proposed length extension. Revisit [the mechanism](../theory/README.md#trace-one-question-through-validation-and-matching).

Misconception: A character limit can replace an encoded request-byte limit.

Follow-up evidence: The first can pass the character policy. The second fails its 512-code-point cap independently of the existing 4096-byte body limit. Include JSON envelope bytes when checking transport size.
