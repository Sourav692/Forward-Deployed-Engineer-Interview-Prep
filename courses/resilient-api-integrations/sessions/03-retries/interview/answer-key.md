# R03 session answer key

Keep this closed during the attempt. For each prompt, score 0 for an incorrect or unsupported answer, 1 for a partial mechanism, and 2 for an accurate answer tied to evidence and a stated limit. This is session feedback, not the final course readiness rubric.

## R-Q04

The ceilings are 0.25 and 0.5 seconds. Full jitter samples anywhere from zero to each ceiling. Test zero/ceiling endpoints and cap behavior, and use the midpoint only for an inspectable trace.

Transfer evidence: The ceilings are 0.25, 0.3 and 0.3 seconds. Always choosing the ceiling is a boundary test, not uniform sampling.

Remediation: Recalculate the cap before sampling and use injected endpoint samplers.

Misconception: The midpoint of the jitter range is itself uniformly random full jitter.

## R-Q11

401 is a permanent request/authentication outcome under this contract and must stop. A timeout on a write can leave an unknown effect, so replay needs a service-backed contract or reconciliation. Count actual calls and assert the typed final outcomes.

Transfer evidence: Return the successful first response after the elapsed-time check. Replay safety controls another call, not permission to perform the first write.

Remediation: Add a successful-first-write case alongside the unsafe-timeout case.

Misconception: Any available attempt budget permits replay of a permanent response or uncertain write.

## R-Q17

The illustrative upper bound is nine service calls. Place retry ownership in one layer and propagate one operation budget. Distinguish a business decision to resubmit from silently multiplying transport loops.

Transfer evidence: Each wrapper call may satisfy its own budget while total operation time exceeds five seconds. Choose one owner or propagate a single remaining deadline.

Remediation: Trace the outer and inner clocks as well as call counts.

Misconception: An outer wrapper may reset time and attempts without changing the caller guarantee.

## R-Q22

The four midpoint waits are 0.05, 0.1, 0.1, and 0.1 seconds when requests consume no simulated time. Bound attempts and scheduling time, clamp sender timeouts, and stop before a wait that leaves no call budget.

Transfer evidence: Timeout arguments are 1.0 then 0.475 seconds: subtract 0.4 request duration and 0.125 wait from the shared budget. A second 200 with zero elapsed time succeeds.

Remediation: Use a fresh FakeClock and ScriptedSender. Assert calls, waits and final response.

Misconception: Per-attempt timeouts can stay constant after request and wait time consume the budget.
