# R03 reference solution

Review after an independent attempt.

The reference classifies permanent failures, unsafe replay, hinted rate limits, exhaustion, and elapsed budgets into stable errors. It uses one injected clock and sampler, applies the cap before sampling, and never waits after the last attempt. A replay-safe flag represents an established service contract, not proof supplied by an arbitrary header.

The scripted sequence recovers in three calls with midpoint waits of 0.125 and 0.25 seconds. A 0.1-second budget stops before that first wait. The real local HTTP test obtains two 503 responses and a 200 through HTTPX. The synchronous wrapper cannot forcibly cancel an uncooperative sender. Rejecting a late result does not undo a write.

Run the lab's same test path with `--variant solution`, then run `lab/run.py --variant solution`. Open the separate reference notebook only after an independent attempt. R04 will extend service-hint handling. The checkpoint refuses hinted 429 or 503 retries rather than silently ignoring Retry-After.
