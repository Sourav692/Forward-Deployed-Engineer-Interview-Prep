from pathlib import Path
import json
import httpx
import pytest
from crash_course_tools import load_module

COURSE = Path(__file__).resolve().parents[4]
c = load_module(COURSE / "common.py")
sim = load_module(COURSE / "simulator.py")


@pytest.mark.smoke
def test_supported_write_shape(exercise):
    value = exercise.write_contract("Fictional title", "stable-key", supported=True)
    assert (
        value["payload"] == {"title": "Fictional title"}
        and value["replay_safe"] is True
    )


@pytest.mark.exercise
@pytest.mark.parametrize(
    "supported,key,expected",
    [
        (True, None, False),
        (False, "key", False),
        (False, None, False),
        (True, "key", True),
    ],
)
def test_header_is_not_service_cooperation(exercise, supported, key, expected):
    result = exercise.write_contract("Title", key, supported=supported)
    assert result["replay_safe"] is expected
    assert bool(result["headers"]) is expected


@pytest.mark.exercise
@pytest.mark.parametrize(
    "title,key",
    [
        ("", "key"),
        (" ", "key"),
        ("x" * 121, "key"),
        (None, "key"),
        ("Title", "bad\nkey"),
        ("Title", ""),
    ],
)
def test_invalid_write_contract(exercise, title, key):
    with pytest.raises(ValueError):
        exercise.write_contract(title, key, supported=True)


@pytest.mark.exercise
@pytest.mark.parametrize("supported", [True, False])
def test_lost_response_effect_count(exercise, supported):
    clock = c.FakeClock()
    service = sim.TicketService(
        {"POST /tickets": [{"error": "post_commit_timeout"}]}, idempotency=supported
    )
    contract = exercise.write_contract(
        "Fictional write", "stable-key", supported=supported
    )
    with httpx.Client(
        base_url="http://course.local",
        transport=service.transport(clock),
        headers={"Authorization": "Bearer course-write-token"},
    ) as client:
        send = lambda *, timeout: client.post(
            "/tickets",
            json=contract["payload"],
            headers=contract["headers"],
            timeout=timeout,
        )
        opts = dict(
            method="POST",
            replay_safe=contract["replay_safe"],
            clock=clock,
            sleep=clock.sleep,
            uniform=lambda a, b: 0,
        )
        if supported:
            assert c.retry.call_with_retry(send, **opts).status_code == 201
        else:
            with pytest.raises(c.retry.UnsafeReplay):
                c.retry.call_with_retry(send, **opts)
    assert service.side_effects == 1 and service.calls == (2 if supported else 1)


@pytest.mark.exercise
def test_safe_event_fields_and_quota_metadata(exercise):
    secret = "TOKEN_SENTINEL"
    body = "PRIVATE_TITLE_SENTINEL"
    result = exercise.event_record(
        {
            "kind": "attempt",
            "service": "tickets",
            "method": "GET",
            "route": "/tickets/private?token=" + secret,
            "request_id": "req-5",
            "status": 429,
            "attempt": 1,
            "delay": 2,
            "duration": 0.1,
            "category": "response",
            "outcome": "retry",
            "authorization": secret,
            "body": {"title": body},
            "exception": secret,
            "quota_remaining": "7",
            "quota_reset": "2000",
        }
    )
    text = json.dumps(result)
    assert secret not in text and body not in text and result["route"] == "/unknown"
    assert result["quota_remaining"] == 7 and result["request_id"] == "req-5"
    assert set(result) == {
        "kind",
        "service",
        "method",
        "route",
        "request_id",
        "status",
        "attempt",
        "delay",
        "duration",
        "category",
        "outcome",
        "quota_remaining",
        "quota_reset",
    }


@pytest.mark.exercise
def test_malformed_event_values_are_not_raw_diagnostics(exercise):
    result = exercise.event_record(
        {
            "status": "SECRET",
            "route": [],
            "method": {},
            "category": [],
            "outcome": {},
            "delay": float("nan"),
            "duration": -1,
        }
    )
    assert (
        result["status"] is None
        and result["route"] == "/unknown"
        and result["delay"] == result["duration"] == 0
    )


@pytest.mark.exercise
@pytest.mark.parametrize(
    "kind,status,category,expected",
    [
        ("BudgetExceeded", 429, "response", c.LegacyBudgetExceeded),
        ("UnsafeReplay", 503, "response", c.UnsafeWrite),
        ("RetryAfterRequired", 429, "response", c.LegacyRateLimited),
        ("RetryExhausted", 429, "response", c.LegacyRateLimited),
        ("RetryExhausted", None, "timeout", c.LegacyTimeout),
        ("PermanentFailure", 401, "response", c.LegacyAuthentication),
        ("PermanentFailure", 403, "response", c.LegacyPermissionDenied),
        ("RetryExhausted", 503, "response", c.LegacyUnavailable),
    ],
)
def test_final_errors_keep_context_without_leaking_cause(
    exercise, kind, status, category, expected
):
    failure = getattr(c.retry, kind)("SECRET low-level message", 2)
    error = exercise.final_error(
        failure, [{"status": status, "category": category}], request_id="trace-5"
    )
    assert (
        isinstance(error, expected)
        and error.attempts == 2
        and error.request_id == "trace-5"
        and "SECRET" not in str(error)
    )
