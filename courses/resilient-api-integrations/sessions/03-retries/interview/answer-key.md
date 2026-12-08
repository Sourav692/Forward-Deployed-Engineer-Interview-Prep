# R03 session answer key

Keep this closed during the attempt. For each prompt, score 0 for an incorrect or unsupported answer, 1 for a partial mechanism, and 2 for an accurate answer tied to evidence and a stated limit. This is session feedback, not the final course readiness rubric.

## R-Q04

The ceilings are 0.25 and 0.5 seconds. Full jitter samples anywhere from zero to each ceiling. Test zero/ceiling endpoints and cap behavior, and use the midpoint only for an inspectable trace.

Follow-up: change one assumption in the prompt and explain whether the same conclusion still holds. Remediation: revisit the mechanism in the theory and rerun the related independent check.

## R-Q11

401 is a permanent request/authentication outcome under this contract and must stop. A write timeout can leave an unknown effect, so replay needs a service-backed contract or reconciliation. Count actual calls and assert the typed final outcomes.

Follow-up: change one assumption in the prompt and explain whether the same conclusion still holds. Remediation: revisit the mechanism in the theory and rerun the related independent check.

## R-Q17

The illustrative upper bound is nine service calls. Place retry ownership in one layer and propagate one operation budget. Distinguish a business decision to resubmit from silently multiplying transport loops.

Follow-up: change one assumption in the prompt and explain whether the same conclusion still holds. Remediation: revisit the mechanism in the theory and rerun the related independent check.

## R-Q22

The four midpoint waits are 0.05, 0.1, 0.1, and 0.1 seconds when requests consume no simulated time. Bound attempts and scheduling time, clamp sender timeouts, and stop before a wait that leaves no call budget.

Follow-up: change one assumption in the prompt and explain whether the same conclusion still holds. Remediation: revisit the mechanism in the theory and rerun the related independent check.
