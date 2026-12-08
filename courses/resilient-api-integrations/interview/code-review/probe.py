"""Count calls and elapsed time for an explicitly selected review candidate."""

import argparse
import json
from pathlib import Path
import httpx
from crash_course_tools import load_module

HERE = Path(__file__).resolve().parent
c = load_module(HERE.parents[1] / "common.py")


def observe(path):
    candidate = load_module(path)
    clock = c.FakeClock()
    calls = []

    def send(*, timeout):
        calls.append(timeout)
        clock.advance(0.4)
        return httpx.Response(503)

    try:
        candidate.lookup(send, clock=clock, max_attempts=3, budget=1.3)
        outcome = "success"
    except c.retry.RetryFailure as error:
        outcome = type(error).__name__
    return {
        "calls": len(calls),
        "elapsed": round(clock(), 3),
        "budget": 1.3,
        "outcome": outcome,
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--candidate", type=Path, default=HERE / "nested_retries.py")
    parser.add_argument(
        "--check",
        action="store_true",
        help="Require at most three calls within the declared budget",
    )
    args = parser.parse_args()
    result = observe(args.candidate.resolve())
    print(json.dumps(result, indent=2))
    if args.check and (result["calls"] > 3 or result["elapsed"] > result["budget"]):
        raise SystemExit(1)
