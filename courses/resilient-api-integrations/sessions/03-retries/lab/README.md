# R03: bounded retry policy lab

Read [theory](../theory/README.md) or [offline HTML](../theory/lesson.html). This session covers R03-A and R03-B and supplies the earlier sender contract. Allow 90 minutes provisionally: 25 for theory, 45 for implementation/debugging, and 20 for spoken practice. Personal timing remains deferred. Use the course measurement instructions when actual data exists.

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

Retry only the configured transient statuses and selected connect/read timeouts. Permit reads by default and require explicit service-backed replay safety for other methods. Unsafe writes may make their first call, then must stop on an uncertain transient result. A supplied boolean represents an established contract for the exercise. An idempotency header by itself is insufficient proof.

Use capped full jitter, stop at the attempt or elapsed limit, and never sleep after the last attempt. Emit attempt outcome, category/status, and chosen delay to the supplied event list. Do not log tokens or bodies. A hinted transient response returns `RetryAfterRequired` in this checkpoint, leaving deadline-aware Retry-After handling to R04. `RateLimited` remains a compatibility name for the same error.

For R04, the signature also accepts optional `hint_delay(response)`. The default is None, retaining the R03 handoff. The R04 adapter returns a finite nonnegative parsed delay to the same loop. Do not create another owner. When supplied, attempt exhaustion precedes hint calculation, invalid output returns RetryAfterRequired and the common remaining-budget guard still prevents a wait that cannot fit. The new hook checks preserve all original R03 cases.

```bash
uv run --locked --group integrations pytest -q courses/resilient-api-integrations/sessions/03-retries/lab/tests --variant starter
uv run --locked --group integrations python courses/resilient-api-integrations/sessions/03-retries/lab/run.py --variant starter
```

The complete reference has 41 checks, including the smoke case. The untouched starter deliberately fails independent behavior checks. The scripted 503, 503, 200 trace should show three calls, midpoint waits of 0.125 and 0.25 seconds, and a final success event. The fake clock advances without real sleeping.

## Caller and event contract

The result is the successful 2xx response. Failures raise one of the supplied `RetryFailure` subclasses. Its `attempts` field counts calls already made, including the last failed call. Read methods here are GET, HEAD and OPTIONS, ignoring method case and surrounding whitespace. Other methods require `replay_safe=True` before a second call. A successful first write is returned normally.

Use `PermanentFailure` for an excluded response or other HTTPX transport error, `UnsafeReplay` for an eligible failure on an unsafe operation, `RetryAfterRequired` for an eligible replay-safe response carrying the header, `RetryExhausted` when no attempts remain, and `BudgetExceeded` when time is exhausted or the next wait leaves no call budget. Check elapsed time before accepting even a successful response. Replay safety precedes the hint handoff. The hint handoff precedes attempt exhaustion. Neither handoff sleeps in this checkpoint.

Validate policy settings before calling the sender. Attempt counts are positive integers excluding booleans. Budget and per-attempt timeout are finite and positive. Base and cap are finite and nonnegative. The method must be a nonempty string. Invalid settings or an injected sampler returning a nonfinite/out-of-interval value raise `ValueError`. The exercise assumes numeric timing inputs. A zero base or cap must remain fast even for a large attempt number.

For inspectable traces, append dictionaries to the caller's event list with `attempt` (one-based), `status` (integer or `None`), `category` (`response`, `timeout`, or `transport`), `outcome`, and `delay` in seconds. Outcomes are `retry`, `success`, `permanent`, `stop` for other transport errors, `unsafe`, `retry_after_required`, `exhausted`, or `budget`. Only `retry` records a chosen wait. Other recorded delays are zero. No call or event is required for invalid settings or a budget exhausted before an attempt. Tests emphasize behavior. Keep the fields useful when explaining your trace.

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

## Reload Python changes in the notebook

After editing `starter/exercise.py`, restart the notebook kernel and run all cells from the top. An existing `exercise` variable still refers to the previously loaded module until the loading cell runs again. Check the printed selected path before interpreting results. Run the terminal tests with `--variant starter`. Successful notebook execution alone does not complete the independent task.

## Completion and cleanup

- [ ] Recover from the scripted sequence and explain each delay.
- [ ] Stop on permanent failure, unsafe replay, attempt exhaustion, and elapsed budget exhaustion.
- [ ] Test zero/ceiling jitter boundaries and the cap.
- [ ] Explain the hinted-429 handoff and the synchronous deadline limitation.
- [ ] Demonstrate the local HTTP test and defend retry ownership.

The fake-clock tests create no services. Stop the optional manual simulator with Ctrl+C. Executed notebooks go to ignored artifacts. The original fixture remains unchanged.
