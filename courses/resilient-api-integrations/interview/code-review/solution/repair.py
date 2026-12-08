"""Reviewer reference: one retry owner receives the whole caller budget."""

from pathlib import Path
from crash_course_tools import find_repo, load_module

c = load_module(find_repo(Path(__file__)) / "courses/resilient-api-integrations/common.py")


def lookup(send, *, clock, max_attempts=3, budget=1.3):
    return c.retry.call_with_retry(
        send,
        max_attempts=max_attempts,
        budget=budget,
        clock=clock,
        sleep=clock.sleep,
        base=0,
        cap=0,
    )
