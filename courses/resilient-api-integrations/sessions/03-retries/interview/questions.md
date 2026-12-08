# R03 session interview practice

Attempt these after the independent lab. Use the session tests and observed trace as evidence. These are authored practice questions, not attributed employer questions. Allow approximately 20 minutes across explanation, diagnosis, and the coding discussion.

For the pilot, answer the original questions first. The facilitator then selects one transfer question without showing its answer. Record whether you needed a hint or reference access. The 20-minute allowance is provisional. Record any overrun. The remaining transfer questions are optional follow-up practice.

## R-Q04: Mechanism

Objectives: R03-B.

Calculate the first two full-jitter ceilings for base 0.25 and cap 4. Explain why a midpoint schedule is a test choice.

Retain a brief explanation plus the trace, test result, or code change supporting it.

Transfer option (the facilitator selects one): Set the cap to 0.3 seconds. What are the first three ceilings, and does sampling the maximum still implement full jitter in production?

## R-Q11: Debugging

Objectives: R03-A.

A wrapper sends three requests after a 401 and sends another POST after a read timeout. Identify two distinct policy defects and regression checks.

Retain a brief explanation plus the trace, test result, or code change supporting it.

Transfer option (the facilitator selects one): The first POST returns 201. Must the wrapper reject it because replay_safe is false? Demonstrate a counterexample to that proposed fix.

## R-Q17: Tradeoff

Objectives: R03-A/B.

A caller retries three times around a wrapper that can make three calls. Explain the possible amplification and where the shared budget belongs.

Retain a brief explanation plus the trace, test result, or code change supporting it.

Transfer option (the facilitator selects one): A caller proposes resetting the five-second budget each time it invokes the wrapper. What operation-level guarantee is lost?

## R-Q22: Coding

Objectives: R03-A/B.

Adapt the policy to five attempts, base 0.1, cap 0.2, and an injected midpoint sampler. Stop safely if a proposed wait consumes the remaining budget.

Retain a brief explanation plus the trace, test result, or code change supporting it.

Transfer option (the facilitator selects one): Use the supplied fake clock: first 503 consumes 0.4 seconds, total budget is 1 second, per-attempt timeout is 5 seconds, and midpoint jitter uses the default base. Predict both timeout arguments before running.
