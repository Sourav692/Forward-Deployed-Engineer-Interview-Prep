"""Candidate review input: reproduce its call count before repairing it."""

from pathlib import Path
from crash_course_tools import find_repo, load_module

c = load_module(find_repo(Path(__file__)) / "courses/resilient-api-integrations/common.py")


def lookup(send, *, clock, max_attempts=3, budget=1.3):
    for outer in range(2):
        try:
            return c.retry.call_with_retry(
                send,
                max_attempts=max_attempts,
                budget=budget,
                clock=clock,
                sleep=clock.sleep,
                base=0,
                cap=0,
            )
        except c.retry.RetryFailure:
            if outer == 1:
                raise
