# D03 session interview practice

Attempt these after the independent lab. Use the session tests and observed trace as evidence. These are authored practice questions, not attributed employer questions. Allow approximately 20 minutes across explanation, diagnosis, and the coding discussion.

For the pilot, answer the original questions first. The facilitator then selects one transfer question without showing its answer. Record whether you needed a hint or reference access. The 20-minute allowance is provisional. Record any overrun. The remaining transfer questions are optional follow-up practice.

## D-Q05: Mechanism

Objectives: D03-A.

Trace a laptop request to the API and then PostgreSQL. Explain which ports are published and why localhost fails inside the API.

Retain a brief explanation plus the trace, test result, or code change supporting it.

Transfer option (the facilitator selects one): The host port changes from 18803 to 18813. Which API-to-database address must change? Explain before checking the runtime flags.

## D-Q06: Mechanism

Objectives: D03-B.

Compare the knowledge bind mount, database named volume, and Redis memory after container recreation.

Retain a brief explanation plus the trace, test result, or code change supporting it.

Transfer option (the facilitator selects one): The API is recreated while the host file and database volume are retained. Which state should you verify rather than infer from a running process?

## D-Q12: Debugging

Objectives: D03-A/B.

The document endpoint shows an edited fact, but the repeated question returns the old answer. State the evidence to collect before restarting anything.

Retain a brief explanation plus the trace, test result, or code change supporting it.

Transfer option (the facilitator selects one): A never-before-used question also reads old facts. What evidence would distinguish mount visibility from the previous cached-question case?

## D-Q18: Tradeoff

Objectives: D03-B.

Choose a cache policy when document edits must become visible promptly. Explain the tradeoff between TTL alone and a revision-aware key.

Retain a brief explanation plus the trace, test result, or code change supporting it.

Transfer option (the facilitator selects one): Two document revisions coexist. What must every cache read and write agree on if you propose a revision-aware key?

## D-Q19: Tradeoff

Objectives: D03-B.

History survives container replacement. Explain what additional recovery evidence is needed before calling the system production-ready.

Retain a brief explanation plus the trace, test result, or code change supporting it.

Transfer option (the facilitator selects one): The named volume is lost with the host. Which pilot observation still applies, and what recovery claim is unsupported?

## D-Q23: Coding

Objectives: D03-A/B.

Make the hostname selector honor a new database/cache environment override while preserving defaults. Diagnose and repair the separate protected-path write failure.

Retain a brief explanation plus the trace, test result, or code change supporting it.

Transfer option (the facilitator selects one): Use only PGHOST=review-db while CACHE_HOST is absent. Predict the selector result, then demonstrate it without editing defaults or running as root.
