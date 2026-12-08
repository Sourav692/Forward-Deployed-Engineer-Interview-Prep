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


RateLimited = RetryAfterRequired  # Compatibility name for a hinted 429.


def jitter_delay(attempt, *, base=0.25, cap=4.0, uniform=random.uniform):
    if not isinstance(attempt, int) or isinstance(attempt, bool) or attempt < 1:
        raise ValueError("attempt must be a positive integer")
    if not all(math.isfinite(x) and x >= 0 for x in (base, cap)):
        raise ValueError("base and cap must be finite and nonnegative")
    # Avoid constructing an enormous power once the cap has already been reached.
    ceiling = min(base, cap)
    for _ in range(attempt - 1 if ceiling else 0):
        if ceiling >= cap:
            break
        ceiling = min(cap, ceiling * 2)
    value = uniform(0.0, ceiling)
    if not math.isfinite(value) or not 0 <= value <= ceiling:
        raise ValueError("uniform returned a value outside the jitter interval")
    return value


def call_with_retry(send, *, method="GET", replay_safe=False, max_attempts=3,
                    budget=5.0, attempt_timeout=1.0, base=0.25, cap=4.0,
                    clock=time.monotonic, sleep=time.sleep,
                    uniform=random.uniform, events=None, hint_delay=None):
    """Return a response or a stable final error, never replaying an unsafe write.

    The budget bounds scheduling and rejects late results. A synchronous sender
    must honor its timeout; this function cannot forcibly cancel an in-flight call.
    """
    if not isinstance(max_attempts, int) or isinstance(max_attempts, bool) or max_attempts < 1:
        raise ValueError("max_attempts must be a positive integer")
    if not all(math.isfinite(x) and x > 0 for x in (budget, attempt_timeout)):
        raise ValueError("budget and attempt_timeout must be finite and positive")
    if not all(math.isfinite(x) and x >= 0 for x in (base, cap)):
        raise ValueError("base and cap must be finite and nonnegative")
    if not isinstance(method, str) or not method.strip():
        raise ValueError("method must be a nonempty string")
    method = method.strip().upper()
    eligible_operation = method in {"GET", "HEAD", "OPTIONS"} or replay_safe is True
    deadline = clock() + budget
    events = events if events is not None else []
    for attempt in range(1, max_attempts + 1):
        remaining = deadline - clock()
        if remaining <= 0:
            raise BudgetExceeded("No time remains for another attempt", attempt - 1)
        status = None
        category = "response"
        response = None
        try:
            response = send(timeout=min(attempt_timeout, remaining))
            status = response.status_code
            if not isinstance(status, int) or not 100 <= status <= 599:
                raise PermanentFailure("Invalid response status", attempt)
        except (httpx.ConnectTimeout, httpx.ReadTimeout):
            category = "timeout"
        except httpx.HTTPError as exc:
            events.append({"attempt": attempt, "status": None, "category": "transport", "outcome": "stop", "delay": 0})
            raise PermanentFailure("Transport failure outside this retry policy", attempt) from exc
        if clock() >= deadline:
            events.append({"attempt": attempt, "status": status, "category": category, "outcome": "budget", "delay": 0})
            raise BudgetExceeded("Sender consumed the remaining budget", attempt)
        if status is not None and 200 <= status < 300:
            events.append({"attempt": attempt, "status": status, "category": category, "outcome": "success", "delay": 0})
            return response
        transient = category == "timeout" or status in {408, 429, 502, 503, 504}
        if not transient:
            events.append({"attempt": attempt, "status": status, "category": category, "outcome": "permanent", "delay": 0})
            raise PermanentFailure("Response is not eligible for retry", attempt)
        if not eligible_operation:
            events.append({"attempt": attempt, "status": status, "category": category, "outcome": "unsafe", "delay": 0})
            raise UnsafeReplay("Write outcome may be unknown; reconcile instead of replaying", attempt)
        hinted = response is not None and response.headers.get("Retry-After") is not None
        if hinted and hint_delay is None:
            events.append({"attempt": attempt, "status": status, "category": category, "outcome": "retry_after_required", "delay": 0})
            raise RetryAfterRequired("Retry-After requires the service-hint policy taught in R04", attempt)
        if attempt == max_attempts:
            events.append({"attempt": attempt, "status": status, "category": category, "outcome": "exhausted", "delay": 0})
            raise RetryExhausted("Attempt budget exhausted", attempt)
        if hinted:
            try:
                delay = hint_delay(response)
                if not math.isfinite(delay) or delay < 0:
                    raise ValueError("Invalid service-hint delay")
            except (ValueError, TypeError, OverflowError) as error:
                events.append({"attempt": attempt, "status": status, "category": category, "outcome": "retry_after_required", "delay": 0})
                raise RetryAfterRequired("Retry-After could not be honored by the supplied policy", attempt) from error
        else:
            delay = jitter_delay(attempt, base=base, cap=cap, uniform=uniform)
        if delay >= deadline - clock():
            events.append({"attempt": attempt, "status": status, "category": category, "outcome": "budget", "delay": 0})
            raise BudgetExceeded("Backoff leaves no time for another attempt", attempt)
        events.append({"attempt": attempt, "status": status, "category": category, "outcome": "retry", "delay": delay})
        sleep(delay)
