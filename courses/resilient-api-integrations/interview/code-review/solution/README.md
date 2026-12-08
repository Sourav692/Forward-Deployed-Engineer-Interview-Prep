# Retry-wrapper review key

The planted outer loop restarts the complete three-attempt policy twice, resetting the budget. The supplied probe observes six calls and 2.4 seconds against a 1.3-second caller budget. Its check exits nonzero. A wrapper can therefore satisfy each inner budget while violating the business operation's limit.

The [reference repair](repair.py) calls one retry owner with the complete caller budget. The probe then observes three calls, 1.2 seconds and RetryExhausted. Run:

```bash
uv run --locked --group integrations python courses/resilient-api-integrations/interview/code-review/probe.py --candidate courses/resilient-api-integrations/interview/code-review/solution/repair.py --check
```

The regression must count actual service calls and elapsed time. A successful return alone would miss amplification. A business caller may deliberately start a new operation, but that decision needs explicit semantics and another caller budget rather than a silent catch-and-repeat loop.

If the reduced budget cannot fit further work, the existing owner stops with its budget error. Keep the synchronous cancellation limitation. Do not claim that this repair guarantees every network call physically returns before the budget.
