# Generated from solutions/06_safe_writes_and_diagnostics.ipynb. Do not edit.

import math
import re
from integrations_course import c
from integrations_course.checkpoints import retries as retry

def write_contract(title, key=None, *, supported=False):
    if not isinstance(title, str) or not title.strip() or len(title) > 120:
        raise ValueError("Use a nonempty title up to 120 characters")
    if key is not None and (
        not isinstance(key, str) or re.fullmatch(r"[A-Za-z0-9_-]{1,128}", key) is None
    ):
        raise ValueError("Use a safe idempotency key up to 128 characters")
    enabled = supported is True and key is not None
    return {
        "payload": {"title": title},
        "headers": {"Idempotency-Key": key} if enabled else {},
        "replay_safe": enabled,
    }

def event_record(data):
    if not isinstance(data, dict):
        raise ValueError("Event input must be an object")

    def identifier(name, default):
        value = data.get(name)
        return (
            value
            if isinstance(value, str) and re.fullmatch(r"[A-Za-z0-9_-]{1,64}", value)
            else default
        )

    def number(name):
        value = data.get(name, 0)
        return (
            value
            if isinstance(value, (int, float))
            and not isinstance(value, bool)
            and math.isfinite(value)
            and value >= 0
            else 0
        )

    status = data.get("status")
    if (
        not isinstance(status, int)
        or isinstance(status, bool)
        or not 100 <= status <= 599
    ):
        status = None
    route = data.get("route")
    if not isinstance(route, str) or route not in {"/tickets", "/tickets/{id}"}:
        route = "/unknown"
    method = data.get("method")
    if not isinstance(method, str) or method not in {"GET", "POST", "HEAD", "OPTIONS"}:
        method = "OTHER"
    allowed = {
        "response",
        "timeout",
        "transport",
        "budget",
        "rate_limited",
        "unavailable",
        "bad_response",
        "authentication",
        "permission",
        "not_found",
        "conflict",
        "unsafe_write",
        "integration",
    }
    category = (
        data.get("category")
        if isinstance(data.get("category"), str) and data["category"] in allowed
        else "integration"
    )
    outcomes = {
        "retry",
        "success",
        "permanent",
        "stop",
        "unsafe",
        "retry_after_required",
        "exhausted",
        "budget",
        "failure",
    }
    outcome = (
        data.get("outcome")
        if isinstance(data.get("outcome"), str) and data["outcome"] in outcomes
        else "failure"
    )
    record = {
        "kind": "attempt" if data.get("kind") == "attempt" else "final",
        "service": identifier("service", "unknown"),
        "method": method,
        "route": route,
        "request_id": identifier("request_id", "invalid"),
        "status": status,
        "attempt": int(number("attempt")),
        "delay": number("delay"),
        "duration": number("duration"),
        "category": category,
        "outcome": outcome,
    }
    for field in ["quota_remaining", "quota_reset"]:
        value = data.get(field)
        if (
            isinstance(value, str)
            and value.isascii()
            and value.isdigit()
            and len(value) <= 12
        ):
            record[field] = int(value)
    return record

def final_error(failure, events, *, request_id):
    """Convert the existing retry owner's final error without leaking its cause."""
    import httpx

    last = events[-1] if events else {}
    status = last.get("status")
    if isinstance(failure, retry.UnsafeReplay):
        cls = c.UnsafeWrite
    elif isinstance(failure, retry.BudgetExceeded):
        cls = c.LegacyBudgetExceeded
    elif isinstance(failure, retry.RetryAfterRequired):
        cls = c.LegacyRateLimited
    elif last.get("category") == "timeout" or isinstance(
        failure.__cause__, httpx.TimeoutException
    ):
        cls = c.LegacyTimeout
    elif status is not None:
        return c.status_error(status, attempts=failure.attempts, request_id=request_id)
    else:
        cls = c.LegacyUnavailable
    return cls(
        "Integration policy stopped",
        attempts=failure.attempts,
        request_id=request_id,
        status=status,
    )
