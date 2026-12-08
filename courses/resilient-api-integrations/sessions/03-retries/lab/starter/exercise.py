"""Bounded retry policy with explicit replay safety and injected time/randomness."""

import math
import random
import time

import httpx


class RetryFailure(Exception):
    def __init__(self, message, attempts):
        super().__init__(message)
        self.attempts = attempts


class BudgetExceeded(RetryFailure):
    pass


class RetryExhausted(RetryFailure):
    pass


class PermanentFailure(RetryFailure):
    pass


class UnsafeReplay(RetryFailure):
    pass


class RetryAfterRequired(RetryFailure):
    pass


RateLimited = RetryAfterRequired


def jitter_delay(attempt, *, base=0.25, cap=4.0, uniform=random.uniform):
    """Independent task: implement the capped full-jitter interval."""
    return base


def call_with_retry(send, *, method="GET", replay_safe=False, max_attempts=3,
                    budget=5.0, attempt_timeout=1.0, base=0.25, cap=4.0,
                    clock=time.monotonic, sleep=time.sleep,
                    uniform=random.uniform, events=None, hint_delay=None):
    """Runnable single-attempt checkpoint. Complete the retry policy here."""
    return send(timeout=attempt_timeout)
