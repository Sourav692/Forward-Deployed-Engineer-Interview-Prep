# Session answer key

Score each answer 0 for wrong/unsupported, 1 for partial, or 2 for a correct mechanism tied to evidence and a stated limit. This is session feedback, not a calibrated whole-course readiness result.

## D-Q03

FROM chooses the base. WORKDIR sets location. COPY includes context files. RUN installs at build time. ENV supplies defaults. EXPOSE documents an internal port. CMD gives startup defaults and ENTRYPOINT an executable/argument boundary. The launcher execs the server so signals reach its process. Publication still requires a runtime port mapping.

Remediation: Annotate build-time instructions and runtime defaults, then inspect the actual server process and UID. Revisit [the mechanism](../theory/README.md#read-the-dockerfile-as-a-sequence-of-boundaries).

## D-Q04

Layer reuse depends on instructions and relevant prior inputs. Source copied after dependency setup can change without reinstalling dependencies. A changed dependency/lock invalidates installation. Package download caches can speed installation that still executes. Log the actual CACHED and installation steps. Do not promise timings across hosts.

Remediation: Compare the three saved build logs and explain any matching warm-cache layer rather than guessing from elapsed time. Revisit [the mechanism](../theory/README.md#put-stable-dependency-inputs-before-source).

## D-Q10

The first symptom needs document path/copy inspection. Process health does not prove usable knowledge. The second needs image/instance identity: restart retains the original packaged content. Recreate using the new build. Verify one endpoint does not substitute for both boundaries.

Remediation: Inspect fixture availability separately from image identity and verify both ask and version after the repair. Revisit [the mechanism](../theory/README.md#diagnose-the-failed-boundary).

## D-Q11

The import target must be app.main:app and resolve in the application directory. Read startup logs for module errors. The build context must contain dependency metadata and COPY sources. Selecting a Dockerfile does not change that context. Inspect context/filtering and use a shell override to examine packaged paths.

Remediation: Reproduce one wrong module target and one missing context input, keeping their different error evidence. Revisit [the mechanism](../theory/README.md#read-the-dockerfile-as-a-sequence-of-boundaries).

## D-Q17

Run with the explicit UID, preserve read-only application paths and prepare a separate owned writable output path if required. Filter secrets before the builder receives them, also exclude untracked files from Git, and rotate/remediate any real prior exposure. Later-layer deletion does not erase earlier image layers or commits. Locked packages alone do not pin base-image tags.

Remediation: Inspect the fictional sentinel exclusion and denied write, then propose an owned output path and prior-secret remediation. Revisit [the mechanism](../theory/README.md#keep-secrets-outside-the-context-and-history).

## D-Q22

Return the module/object target, all-container interface and port 8000. Create/use UID 10001, preserve dependency-before-source order and exec startup. Start the same image with another host mapping and prove both endpoints, runtime UID and a denied protected write. This is config plus live evidence, not a string-only Dockerfile test.

Remediation: Rerun selected launch checks and the real two-container UID/permissions verifier after repairing the recipe. Revisit [the mechanism](../theory/README.md#read-the-dockerfile-as-a-sequence-of-boundaries).
