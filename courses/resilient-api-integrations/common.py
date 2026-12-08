"""Supplied integration checkpoint: types, validation, clocks and earlier policy.

No candidate implementation is selected here. The reviewed R03 reference is an
explicit prerequisite checkpoint for later sessions, not a missing-file fallback.
"""

from datetime import datetime, timezone
import math
from pathlib import Path
import re
import time
import uuid

import httpx
from crash_course_tools import load_exercise

COURSE = Path(__file__).resolve().parent
retry = load_exercise(COURSE / "sessions/03-retries/lab", variant="solution")


class LegacyError(Exception):
    code = "integration"

    def __init__(
        self, message="Integration failed", *, attempts=0, request_id=None, status=None
    ):
        super().__init__(message)
        self.attempts, self.request_id, self.status = attempts, request_id, status
        self.category = self.code


class LegacyTimeout(LegacyError):
    code = "timeout"


class LegacyBudgetExceeded(LegacyTimeout):
    code = "budget"


class LegacyRateLimited(LegacyError):
    code = "rate_limited"


class LegacyUnavailable(LegacyError):
    code = "unavailable"


class LegacyBadResponse(LegacyError):
    code = "bad_response"


class LegacyAuthentication(LegacyError):
    code = "authentication"


class LegacyPermissionDenied(LegacyError):
    code = "permission"


class LegacyNotFound(LegacyError):
    code = "not_found"


class LegacyConflict(LegacyError):
    code = "conflict"


class UnsafeWrite(LegacyUnavailable):
    code = "unsafe_write"


class FakeClock:
    def __init__(self, start=0):
        self.now = float(start)
        self.waits = []

    def __call__(self):
        return self.now

    def advance(self, value):
        self.now += value

    def sleep(self, value):
        self.waits.append(value)
        self.advance(value)


def positive(value, name):
    if (
        isinstance(value, bool)
        or not isinstance(value, (float, int))
        or not math.isfinite(value)
        or value <= 0
    ):
        raise ValueError(f"{name} must be finite and positive")
    return float(value)


def request_id(value=None):
    value = uuid.uuid4().hex if value is None else value
    if (
        not isinstance(value, str)
        or re.fullmatch(r"[A-Za-z0-9_-]{1,64}", value) is None
    ):
        raise ValueError("Use a non-secret request ID of 1 through 64 safe characters")
    return value


def ticket_id(value):
    if (
        not isinstance(value, str)
        or re.fullmatch(r"[A-Za-z0-9_-]{1,80}", value) is None
    ):
        raise ValueError("Invalid ticket identifier")
    return value


def ticket(value):
    if (
        not isinstance(value, dict)
        or not isinstance(value.get("id"), str)
        or not value["id"].strip()
    ):
        raise LegacyBadResponse("Ticket requires a string id")
    if not isinstance(value.get("title"), str) or not value["title"].strip():
        raise LegacyBadResponse("Ticket requires a nonempty title")
    if not isinstance(value.get("status"), str) or value["status"] not in {
        "open",
        "closed",
    }:
        raise LegacyBadResponse("Ticket status violates the contract")
    return {key: value[key] for key in ["id", "title", "status"]}


def page(value, decoder=ticket):
    if (
        not isinstance(value, dict)
        or not isinstance(value.get("snapshot"), str)
        or not value["snapshot"]
    ):
        raise LegacyBadResponse("Page requires a snapshot identifier")
    if "next_cursor" not in value:
        raise LegacyBadResponse("Page requires next_cursor")
    cursor = value.get("next_cursor")
    if cursor is not None and (not isinstance(cursor, str) or not cursor):
        raise LegacyBadResponse("Page cursor must be a nonempty string or null")
    if not isinstance(value.get("items"), list):
        raise LegacyBadResponse("Page items must be a list")
    return {
        "snapshot": value["snapshot"],
        "next_cursor": cursor,
        "items": [decoder(item) for item in value["items"]],
    }


def status_error(status, *, attempts=1, request_id=None):
    cls = {
        401: LegacyAuthentication,
        403: LegacyPermissionDenied,
        404: LegacyNotFound,
        409: LegacyConflict,
        429: LegacyRateLimited,
    }.get(status)
    if cls is None:
        cls = LegacyUnavailable if status >= 500 else LegacyBadResponse
    return cls(
        "HTTP outcome requires caller action",
        attempts=attempts,
        request_id=request_id,
        status=status,
    )


def json_object(response):
    try:
        value = response.json()
    except (ValueError, UnicodeDecodeError):
        raise LegacyBadResponse("Response is not usable JSON") from None
    if not isinstance(value, dict):
        raise LegacyBadResponse("Response must be an object")
    return value


def timeout_values(values=None):
    config = {"connect": 2.0, "read": 8.0, "write": 5.0, "pool": 2.0}
    if values is not None:
        if not isinstance(values, dict) or set(values) - set(config):
            raise ValueError("Unknown timeout phase")
        config.update(values)
    return {name: positive(value, name) for name, value in config.items()}


def phase_timeout(config, remaining):
    positive(remaining, "remaining budget")
    return httpx.Timeout(
        **{name: min(value, remaining) for name, value in config.items()}
    )


def relative_path(path):
    if (
        not isinstance(path, str)
        or not path.startswith("/")
        or path.startswith("//")
        or "\\" in path
        or any(ord(ch) < 32 for ch in path)
    ):
        raise ValueError("Use a relative same-service path")
    return path


def outgoing_headers(trace, headers=None):
    if headers is not None and not isinstance(headers, dict):
        raise ValueError("Headers must be a mapping")
    if any(
        not isinstance(key, str) or not isinstance(value, str)
        for key, value in (headers or {}).items()
    ):
        raise ValueError("Header names and values must be strings")
    if any(key.lower() in {"authorization", "x-request-id"} for key in (headers or {})):
        raise ValueError("Authentication and request ID are owned by the client")
    return {"X-Request-ID": trace, **(headers or {})}
