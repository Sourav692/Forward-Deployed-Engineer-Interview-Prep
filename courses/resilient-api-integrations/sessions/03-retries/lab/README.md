# R03: bounded retry policy lab

Read [theory](../theory/README.md) or [offline HTML](../theory/lesson.html). This pilot covers R03-A and R03-B and supplies the earlier sender contract. Allow 90 minutes provisionally: 25 for theory, 45 for implementation/debugging, and 20 for spoken practice. Learner timing is measured in CC-04.

Run commands from the repository root after the shared setup. Add the integrations dependency group and select that environment in the notebook editor:

```bash
uv sync --locked --group integrations
uv run --locked --group integrations pytest -q courses/resilient-api-integrations/sessions/03-retries/lab/tests --variant starter -m smoke
uv run --locked --group integrations python courses/resilient-api-integrations/sessions/03-retries/lab/run.py --variant starter
```

The untouched starter makes one request and returns the first 503. Its smoke check succeeds because a single 200 works, but it has not implemented retries. `walkthrough.ipynb` inspects that behavior using the same selected Python module and fictional fixture. Do not mistake a runnable starter for a passing policy.

## Build the backoff helper first

Work in `starter/exercise.py`. Calculate the attempt's exponential ceiling, cap it, and pass zero and that ceiling to the injected sampler. Return the sampled value, not the ceiling. Use the supplied boundary sampler in the focused checks to see the difference between waiting as long as allowed and sampling anywhere in the interval.

```bash
uv run --locked --group integrations pytest -q courses/resilient-api-integrations/sessions/03-retries/lab/tests --variant starter -k full_jitter_bounds
```

Make those four cases pass before building the complete loop. Then inspect the fake clock and scripted sender: one call consumes one fixture entry, and an injected sleep advances the clock without waiting on the laptop. Predict the next decision after the first 503.

## Implement one policy independently

Complete `jitter_delay` and `call_with_retry` in `starter/exercise.py`, preserving the supplied interface and error classes. The sender accepts a timeout and returns an HTTPX response or raises a transport exception. It must not call `raise_for_status` before returning, because status classification belongs inside this policy. Supply at most the remaining budget to the sender. This synchronous contract cannot forcibly cancel a sender that ignores its timeout.

Retry only the configured transient statuses and selected connect/read timeouts. Permit reads by default and require explicit service-backed replay safety for other methods. Unsafe writes may make their first call, then must stop on an uncertain transient result. A supplied boolean represents an established contract for the exercise; an idempotency header by itself is insufficient proof.

Use capped full jitter, stop at the attempt or elapsed limit, and never sleep after the last attempt. Emit attempt outcome, category/status, and chosen delay to the supplied event list. Do not log tokens or bodies. A hinted transient response returns `RetryAfterRequired` in this checkpoint, leaving deadline-aware Retry-After handling to R04. `RateLimited` remains a compatibility name for the same error.

```bash
uv run --locked --group integrations pytest -q courses/resilient-api-integrations/sessions/03-retries/lab/tests --variant starter
uv run --locked --group integrations python courses/resilient-api-integrations/sessions/03-retries/lab/run.py --variant starter
```

The complete reference has 36 checks, including the smoke case. The untouched starter deliberately fails independent behavior checks. The scripted 503, 503, 200 trace should show three calls, midpoint waits of 0.125 and 0.25 seconds, and a final success event. The fake clock advances without real sleeping.

## Debug a budget failure

Change the fixture-driven experiment to a 0.1-second total budget with the same midpoint sampler. The first proposed wait is 0.125 seconds. Verify that the policy returns a budget failure after one call without sleeping or issuing another request. Then use a successful sender that advances the clock beyond the remaining budget and verify the late result is rejected.

For the changed requirement, run five attempts with a 0.1-second base and a 0.2-second cap. Predict the four midpoint waits before running. A correct general policy should not depend on the three-attempt fixture. Explain how a caller-owned retry loop would affect the intended budget.

## Observe a real local HTTP recovery

The test suite starts an ephemeral loopback server for its real-HTTP case and shuts it down afterward. For manual inspection, start `simulator.py` in another terminal:

```bash
uv run --locked --group integrations python courses/resilient-api-integrations/sessions/03-retries/lab/simulator.py
```

It returns 503 for the first two requests and 200 thereafter. Restart it to reset the sequence. The reference's real-HTTP test uses the same retry function and an HTTPX client with environment proxy settings disabled. No external account is required.

Use [hints](hints.md), then the [reference solution](solution/README.md). Finish with [session interview prompts](../interview/questions.md) before reading the [answer key](../interview/answer-key.md).

## Completion and cleanup

- [ ] Recover from the scripted sequence and explain each delay.
- [ ] Stop on permanent failure, unsafe replay, attempt exhaustion, and elapsed budget exhaustion.
- [ ] Test zero/ceiling jitter boundaries and the cap.
- [ ] Explain the hinted-429 handoff and the synchronous deadline limitation.
- [ ] Demonstrate the local HTTP test and defend retry ownership.

The fake-clock tests create no services. Stop the optional manual simulator with Ctrl+C. Executed notebooks go to ignored artifacts; the original fixture remains unchanged.
