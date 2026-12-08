"""Observe an explicitly selected retry wrapper on one of two failure sequences."""

import argparse
import json
from pathlib import Path
import httpx
from crash_course_tools import load_module

HERE = Path(__file__).resolve().parent
c = load_module(HERE.parents[1] / "common.py")


def observe(candidate, variant):
    clock, calls = c.FakeClock(), []
    status, duration, attempts, budget = (503, 0.4, 3, 1.3) if variant == "a" else (401, 0.25, 2, 0.7)

    def send(*, timeout):
        calls.append(timeout)
        clock.advance(duration)
        return httpx.Response(status)

    try:
        load_module(candidate).lookup(send, clock=clock, max_attempts=attempts, budget=budget)
        outcome = "returned"
    except c.retry.RetryFailure as error:
        outcome = type(error).__name__
    expected_calls = 3 if variant == "a" else 1
    expected_outcome = "RetryExhausted" if variant == "a" else "PermanentFailure"
    passed = len(calls) == expected_calls and clock() <= budget and outcome == expected_outcome
    return {"variant": variant, "status": status, "calls": len(calls), "elapsed": round(clock(), 3), "outcome": outcome, "pass": passed}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--variant", choices=["a", "b"], default="a")
    parser.add_argument("--candidate", type=Path, default=HERE.parent / "code-review/nested_retries.py")
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    observed = observe(args.candidate.resolve(), args.variant)
    print(json.dumps(observed, indent=2))
    raise SystemExit(1 if args.check and not observed["pass"] else 0)
