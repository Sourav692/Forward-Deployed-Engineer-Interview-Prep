# R03 hints

Read one hint, then return to the independent Python task.

1. Classify the signal and operation before computing a wait. Unsafe write replay must stop after the first uncertain result.
2. Use one deadline from the injected monotonic clock. Check it before scheduling a call and after the sender returns.
3. Stop at the attempt limit before sleeping. A delay that consumes the remaining budget leaves no time for a new call.
4. Sample from zero to the capped exponential ceiling. Inject the sampler and sleep function so tests inspect decisions without waiting.
