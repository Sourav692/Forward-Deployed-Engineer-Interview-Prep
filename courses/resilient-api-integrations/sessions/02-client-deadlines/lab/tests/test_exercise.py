from pathlib import Path
import json
import httpx
import pytest
from crash_course_tools import load_module

COURSE = Path(__file__).resolve().parents[4]
c = load_module(COURSE / "common.py")
sim = load_module(COURSE / "simulator.py")


@pytest.mark.smoke
def test_runnable_client(exercise):
    transport = httpx.MockTransport(
        lambda request: httpx.Response(
            200, json={"id": "1", "title": "Example", "status": "open"}
        )
    )
    with exercise.LegacyClient(
        "http://course.local", "course-read-token", transport=transport
    ) as client:
        assert client.get_json("/tickets/1")["id"] == "1"


@pytest.mark.exercise
def test_auth_trace_and_closure(exercise):
    state = sim.TicketService()
    with exercise.LegacyClient(
        "http://course.local", "course-read-token", transport=state.transport()
    ) as client:
        assert client.get_ticket("1", request_id="trace-02")["id"] == "1"
        assert state.observed[0]["request_id"] == "trace-02"
    assert client.http.is_closed
    with pytest.raises(c.LegacyUnavailable):
        client.get_ticket("1")


@pytest.mark.exercise
@pytest.mark.parametrize(
    "status,error",
    [
        (400, c.LegacyBadResponse),
        (401, c.LegacyAuthentication),
        (403, c.LegacyPermissionDenied),
        (404, c.LegacyNotFound),
        (429, c.LegacyRateLimited),
        (503, c.LegacyUnavailable),
    ],
)
def test_stable_http_errors_without_retry(exercise, status, error):
    state = sim.TicketService({"GET /tickets/{id}": [{"status": status}]})
    with exercise.LegacyClient(
        "http://course.local", "course-read-token", transport=state.transport()
    ) as client:
        with pytest.raises(error) as result:
            client.get_ticket("1", request_id="trace-error")
    assert (
        result.value.attempts == 1
        and result.value.request_id == "trace-error"
        and state.calls == 1
    )


@pytest.mark.exercise
@pytest.mark.parametrize(
    "signal,error",
    [
        ("connect_timeout", c.LegacyTimeout),
        ("read_timeout", c.LegacyTimeout),
        ("write_timeout", c.LegacyTimeout),
        ("pool_timeout", c.LegacyTimeout),
        ("connect_error", c.LegacyUnavailable),
    ],
)
def test_stable_transport_failure(exercise, signal, error):
    state = sim.TicketService({"GET /tickets/{id}": [{"error": signal}]})
    with exercise.LegacyClient(
        "http://course.local", "course-read-token", transport=state.transport()
    ) as client:
        with pytest.raises(error):
            client.get_ticket("1")
    assert state.calls == 1


@pytest.mark.exercise
@pytest.mark.parametrize(
    "body",
    [
        None,
        [],
        {"id": 3, "title": "a", "status": "open"},
        {"id": "1", "status": "open"},
        {"id": "1", "title": "a", "status": []},
        {"id": "1", "title": "a", "status": "invented"},
    ],
)
def test_shape_and_required_types(exercise, body):
    state = sim.TicketService({"GET /tickets/{id}": [{"body": body}]})
    with exercise.LegacyClient(
        "http://course.local", "course-read-token", transport=state.transport()
    ) as client:
        with pytest.raises(c.LegacyBadResponse):
            client.get_ticket("1")


@pytest.mark.exercise
def test_optional_field_and_malformed_json(exercise):
    body = {
        "id": "1",
        "title": "a",
        "status": "open",
        "future_field": "accepted but not part of stable DTO",
    }
    state = sim.TicketService(
        {"GET /tickets/{id}": [{"body": body}, {"malformed_json": True}]}
    )
    with exercise.LegacyClient(
        "http://course.local", "course-read-token", transport=state.transport()
    ) as client:
        assert client.get_ticket("1") == {"id": "1", "title": "a", "status": "open"}
        with pytest.raises(c.LegacyBadResponse):
            client.get_ticket("1")


@pytest.mark.exercise
def test_phase_clamp_and_late_response(exercise):
    clock = c.FakeClock()
    captured = []

    def handler(request):
        captured.append(request.extensions["timeout"])
        clock.advance(2)
        return httpx.Response(200, json={"id": "1", "title": "a", "status": "open"})

    with exercise.LegacyClient(
        "http://course.local",
        "course-read-token",
        transport=httpx.MockTransport(handler),
        clock=clock,
    ) as client:
        with pytest.raises(c.LegacyBudgetExceeded):
            client.get_ticket("1", budget=1)
    assert captured == [{"connect": 1.0, "read": 1.0, "write": 1.0, "pool": 1.0}]


@pytest.mark.exercise
@pytest.mark.parametrize(
    "path",
    [
        "https://other.invalid/tickets/1",
        "//other.invalid/tickets/1",
        "/\\other.invalid",
    ],
)
def test_destination_boundary(exercise, path):
    state = sim.TicketService()
    with exercise.LegacyClient(
        "http://course.local", "course-read-token", transport=state.transport()
    ) as client:
        with pytest.raises(ValueError):
            client.get_json(path)
    assert state.calls == 0
