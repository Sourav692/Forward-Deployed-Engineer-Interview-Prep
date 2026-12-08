from pathlib import Path
import json
import httpx
import pytest
from crash_course_tools import load_module

COURSE = Path(__file__).resolve().parents[4]
c = load_module(COURSE / "common.py")
sim = load_module(COURSE / "simulator.py")


@pytest.mark.smoke
def test_success(exercise):
    assert exercise.classify(status=200) == {
        "retry": False,
        "action": "return",
        "error": None,
    }


@pytest.mark.exercise
@pytest.mark.parametrize(
    "options,action,error",
    [
        (
            {"status": 401, "auth_reason": "expired"},
            "renew_credentials",
            "LegacyAuthentication",
        ),
        (
            {"status": 401, "auth_reason": "invalid"},
            "replace_credentials",
            "LegacyAuthentication",
        ),
        ({"status": 403}, "request_permission", "LegacyPermissionDenied"),
        ({"status": 404}, "check_route_or_id", "LegacyNotFound"),
        ({"status": 400}, "fix_request", "LegacyBadResponse"),
        ({"status": 409}, "reconcile_conflict", "LegacyConflict"),
        ({"status": 500}, "investigate_service", "LegacyUnavailable"),
        ({"signal": "invalid_json"}, "reject_response", "LegacyBadResponse"),
        ({"signal": "schema"}, "reject_response", "LegacyBadResponse"),
        ({"signal": "connect_error"}, "investigate_transport", "LegacyUnavailable"),
    ],
)
def test_failure_contract(exercise, options, action, error):
    result = exercise.classify(**options)
    assert result == {"retry": False, "action": action, "error": error}


@pytest.mark.exercise
@pytest.mark.parametrize("status", [408, 429, 502, 503, 504])
def test_eligible_read_and_unsafe_write(exercise, status):
    assert exercise.classify(status=status)["retry"] is True
    assert exercise.classify(status=status, method="POST")["action"] == "reconcile"
    assert (
        exercise.classify(status=status, method="POST", replay_safe=True)["retry"]
        is True
    )
    if status == 429:
        assert exercise.classify(status=429)["action"] == "honor_hint_or_backoff"


@pytest.mark.exercise
def test_timeout_can_follow_a_committed_write(exercise):
    state = sim.TicketService(
        {"POST /tickets": [{"error": "post_commit_timeout"}]}, idempotency=False
    )
    with httpx.Client(
        base_url="http://course.local",
        transport=state.transport(),
        headers={"Authorization": "Bearer course-write-token"},
    ) as client:
        with pytest.raises(httpx.ReadTimeout):
            client.post("/tickets", json={"title": "Fictional write"})
    assert state.side_effects == 1 and state.calls == 1
    assert (
        exercise.classify(signal="read_timeout", method="POST")["error"]
        == "UnsafeWrite"
    )


@pytest.mark.exercise
@pytest.mark.parametrize("signal", ["connect_timeout", "read_timeout"])
def test_selected_timeout_policy(exercise, signal):
    assert exercise.classify(signal=signal)["retry"] is True
    assert exercise.classify(signal=signal, method="POST")["retry"] is False


@pytest.mark.exercise
@pytest.mark.parametrize(
    "options",
    [
        {"status": None},
        {"status": True},
        {"status": 999},
        {"status": 200, "method": None},
        {"signal": "invented"},
    ],
)
def test_invalid_contract_input(exercise, options):
    with pytest.raises(ValueError):
        exercise.classify(**options)
