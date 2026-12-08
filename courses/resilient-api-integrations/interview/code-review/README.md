# Review a retry wrapper

Attempt this after R06. Keep `solution/` and the session answer key closed. The proposed 15-minute drill is additional practice outside a timed capstone attempt unless your facilitator includes it explicitly.

The unfamiliar implementation in [nested_retries.py](nested_retries.py) wraps the reviewed request policy. Its caller expects at most three service calls under one 1.3-second operation budget. The probe returns 503 every time and advances the fake clock by 0.4 seconds per call. There are no real waits.

From the repository root, reproduce the behavior and retain the failing check:

```bash
uv run --locked --group integrations python courses/resilient-api-integrations/interview/code-review/probe.py
uv run --locked --group integrations python courses/resilient-api-integrations/interview/code-review/probe.py --check
```

State the trigger, actual call/time evidence and violated caller guarantee. Repair `nested_retries.py` or provide another file exposing the same lookup interface. Run the probe with `--candidate path/to/your-file.py --check`. Do not weaken the probe's limits.

Retain the original observation, repaired result, a regression test and a two-minute explanation. Explain whether a business decision to submit a new operation should be hidden inside this wrapper. For a transfer question, reduce the caller budget and describe how the existing retry owner should respond.

After the attempt, use [the separate review key](solution/README.md).
