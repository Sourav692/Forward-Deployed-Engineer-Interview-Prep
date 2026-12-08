"""Acceptance behavior against deterministic failures and real loopback HTTP."""

import json
from pathlib import Path
from threading import Thread

import pytest
from crash_course_tools import load_module

COURSE = Path(__file__).resolve().parents[4]
c = load_module(COURSE / "common.py")
sim = load_module(COURSE / "simulator.py")


def client(exercise, scripts=None, **options):
    clock = c.FakeClock()
    service = sim.TicketService(scripts, idempotency=options.pop("server_keys", True))
    instance = exercise.IntegrationClient(
        "http://course.local",
        "course-write-token",
        transport=service.transport(clock),
        clock=clock,
        wall_clock=lambda: 0,
        uniform=lambda low, high: high / 2,
        **options,
    )
    return instance, service, clock


@pytest.mark.smoke
def test_one_success(exercise):
    sdk, service, clock = client(exercise)
    with sdk:
        assert sdk.get_ticket("1")["id"] == "1"
    assert service.calls == 1


@pytest.mark.exercise
def test_recovery_one_owner_trace_and_metrics(exercise):
    sdk, service, clock = client(
        exercise, {"GET /tickets/{id}": [{"status": 503}, {"status": 503}, {}]}
    )
    with sdk:
        assert sdk.get_ticket("2", request_id="trace-2")["id"] == "2"
    assert service.calls == 3 and clock.waits == [0.125, 0.25]
    assert sdk.metrics["requests"] == 3 and sdk.metrics["retries"] == 2
    assert sdk.metrics["operations"] == 1 and sdk.metrics["failures"] == 0
    assert sdk.metrics["status_classes"] == {"5xx": 2, "2xx": 1}
    assert len(sdk.events) == 4
    assert [row["outcome"] for row in sdk.events] == [
        "retry",
        "retry",
        "success",
        "success",
    ]
    assert all(row["request_id"] == "trace-2" for row in sdk.events)
    assert sdk.events[-1]["duration"] == 0.375


@pytest.mark.exercise
@pytest.mark.parametrize(
    "status,kind",
    [
        (400, c.LegacyBadResponse),
        (401, c.LegacyAuthentication),
        (403, c.LegacyPermissionDenied),
        (404, c.LegacyNotFound),
        (409, c.LegacyConflict),
        (500, c.LegacyUnavailable),
    ],
)
def test_permanent_status_has_one_call_and_stable_error(exercise, status, kind):
    sdk, service, clock = client(
        exercise, {"GET /tickets/{id}": [{"status": status}, {}]}
    )
    with sdk, pytest.raises(kind) as caught:
        sdk.get_ticket("1", request_id="trace-failed")
    assert service.calls == 1 and clock.waits == []
    assert caught.value.attempts == 1 and caught.value.status == status
    assert caught.value.request_id == "trace-failed"
    assert sdk.events[-1]["outcome"] == "failure" and sdk.metrics["failures"] == 1


@pytest.mark.exercise
@pytest.mark.parametrize(
    "fault,calls,kind",
    [
        ("connect_timeout", 3, c.LegacyTimeout),
        ("read_timeout", 3, c.LegacyTimeout),
        ("write_timeout", 1, c.LegacyTimeout),
        ("pool_timeout", 1, c.LegacyTimeout),
        ("connect_error", 1, c.LegacyUnavailable),
    ],
)
def test_transport_selection_is_explicit(exercise, fault, calls, kind):
    sdk, service, clock = client(
        exercise, {"GET /tickets/{id}": [{"error": fault}] * 3}
    )
    with sdk, pytest.raises(kind) as caught:
        sdk.get_ticket("1")
    assert service.calls == calls and caught.value.attempts == calls
    assert len(clock.waits) == calls - 1


@pytest.mark.exercise
@pytest.mark.parametrize(
    "hint,budget,kind,waits,calls",
    [
        ("2", 3, None, [2], 2),
        ("2", 1, c.LegacyBudgetExceeded, [], 1),
        ("bad", 3, c.LegacyRateLimited, [], 1),
        ("Thu, 01 Jan 1970 00:00:02 GMT", 3, None, [2], 2),
    ],
)
def test_service_hints_obey_shared_budget(exercise, hint, budget, kind, waits, calls):
    sdk, service, clock = client(
        exercise,
        {"GET /tickets/{id}": [{"status": 429, "headers": {"Retry-After": hint}}, {}]},
    )
    with sdk:
        if kind:
            with pytest.raises(kind):
                sdk.get_ticket("1", budget=budget)
        else:
            assert sdk.get_ticket("1", budget=budget)["id"] == "1"
    assert clock.waits == waits and service.calls == calls


@pytest.mark.exercise
def test_late_success_and_decode_are_rejected(exercise):
    sdk, service, clock = client(exercise, {"GET /tickets/{id}": [{"elapsed": 2}]})
    with sdk, pytest.raises(c.LegacyBudgetExceeded):
        sdk.get_ticket("1", budget=1)
    assert service.calls == 1 and not clock.waits
    sdk, service, clock = client(exercise)

    def decode(value):
        clock.advance(2)
        return c.ticket(value)

    with sdk, pytest.raises(c.LegacyBudgetExceeded):
        sdk.request_json("GET", "/tickets/1", budget=1, decoder=decode)
    assert sdk.events[-1]["category"] == "budget"


@pytest.mark.exercise
@pytest.mark.parametrize(
    "action",
    [
        {"malformed_json": True},
        {"body": []},
        {"body": {"id": "1", "title": "Fiction", "status": []}},
        {"schema": "v2"},
    ],
)
def test_bad_payload_is_final_and_redacted(exercise, action):
    sdk, service, clock = client(exercise, {"GET /tickets/{id}": [action]})
    with sdk, pytest.raises(c.LegacyBadResponse) as caught:
        sdk.get_ticket("1")
    assert service.calls == 1 and caught.value.attempts == 1
    assert sdk.events[-1]["category"] == "bad_response" and not clock.waits


@pytest.mark.exercise
@pytest.mark.parametrize(
    "supported,key,server_keys", [(False, "key-1", False), (True, None, True)]
)
def test_unknown_write_stops_without_replaying(exercise, supported, key, server_keys):
    sdk, service, clock = client(
        exercise,
        {"POST /tickets": [{"error": "post_commit_timeout"}]},
        idempotency_supported=supported,
        server_keys=server_keys,
    )
    with sdk, pytest.raises(c.UnsafeWrite):
        sdk.create_ticket("Fictional private title", key=key)
    assert service.side_effects == 1 and service.calls == 1 and not clock.waits


@pytest.mark.exercise
def test_supported_key_survives_lost_response_and_conflicting_reuse(exercise):
    sdk, service, clock = client(
        exercise,
        {"POST /tickets": [{"error": "post_commit_timeout"}]},
        idempotency_supported=True,
    )
    with sdk:
        first = sdk.create_ticket(
            "Fictional private title", key="operation-1", request_id="write-1"
        )
        assert sdk.create_ticket("Fictional private title", key="operation-1") == first
        with pytest.raises(c.LegacyConflict):
            sdk.create_ticket("Changed title", key="operation-1")
    assert service.side_effects == 1 and service.calls == 4
    encoded = json.dumps(sdk.events)
    assert (
        "course-write-token" not in encoded and "Fictional private title" not in encoded
    )
    assert "Idempotency-Key" not in encoded and "operation-1" not in encoded
    assert all(row["route"] == "/tickets" for row in sdk.events)


@pytest.mark.exercise
def test_authentication_permission_and_optional_fields(exercise):
    for token, error in [
        ("expired-demo-token", c.LegacyAuthentication),
        ("invalid-demo", c.LegacyAuthentication),
        ("course-read-token", c.LegacyPermissionDenied),
    ]:
        service = sim.TicketService()
        with exercise.IntegrationClient(
            "http://course.local", token, transport=service.transport()
        ) as sdk:
            with pytest.raises(error):
                sdk.create_ticket("Fiction", key="key-1")
        assert service.calls == 1 and service.side_effects == 0
    sdk, service, clock = client(
        exercise,
        {
            "GET /tickets/{id}": [
                {
                    "body": {
                        "id": "1",
                        "title": "Fiction",
                        "status": "open",
                        "optional": "ignored",
                    }
                }
            ]
        },
    )
    with sdk:
        assert "optional" not in sdk.get_ticket("1")


@pytest.mark.exercise
def test_resume_and_changed_page_size_without_duplicates(exercise, tmp_path):
    state = tmp_path / "state.json"
    sdk, service, clock = client(
        exercise, {"GET /tickets": [{}, {"status": 503}] * 2}, max_attempts=1
    )
    with sdk, pytest.raises(c.LegacyUnavailable):
        sdk.list_tickets(state, page_size=2)
    assert len(json.loads(state.read_text())["records"]) == 2
    sdk, service, clock = client(exercise)
    with sdk:
        rows = sdk.list_tickets(state, page_size=1)
        assert {row["id"] for row in rows} == {"1", "2", "3", "4", "5"}
        calls = service.calls
        assert sdk.list_tickets(state) == rows and service.calls == calls


@pytest.mark.exercise
def test_pagination_has_one_total_budget(exercise, tmp_path):
    sdk, service, clock = client(exercise, {"GET /tickets": [{"elapsed": 0.6}] * 5})
    with sdk, pytest.raises(c.LegacyBudgetExceeded):
        sdk.list_tickets(tmp_path / "state.json", page_size=1, budget=1)
    assert service.calls == 2
    assert len(json.loads((tmp_path / "state.json").read_text())["records"]) == 1


@pytest.mark.exercise
def test_changed_schema_adapter_and_pagination(exercise, tmp_path):
    sdk, service, clock = client(
        exercise,
        {
            "GET /tickets/{id}": [{"schema": "v2"}],
            "GET /tickets": [{"schema": "v2"}] * 5,
        },
        schema_version=2,
    )
    with sdk:
        assert sdk.get_ticket("1") == {
            "id": "1",
            "title": "Fictional ticket 1",
            "status": "open",
        }
        assert len(sdk.list_tickets(tmp_path / "v2.json", page_size=1)) == 5
        with pytest.raises(c.LegacyBadResponse):
            sdk.decode_ticket({"id": "2", "ticket_id": "1"})


@pytest.mark.exercise
def test_checkpoint_scope_requires_matching_principal(exercise, tmp_path):
    state = tmp_path / "state.json"
    sdk, service, clock = client(exercise, principal="principal-one")
    with sdk:
        assert len(sdk.list_tickets(state)) == 5
    sdk, service, clock = client(exercise, principal="principal-two")
    with sdk, pytest.raises(c.LegacyBadResponse):
        sdk.list_tickets(state)
    assert service.calls == 0


@pytest.mark.exercise
@pytest.mark.parametrize("version", [3, True, "2"])
def test_unsupported_schema_config_fails_before_requests(exercise, version):
    with pytest.raises(ValueError):
        client(exercise, schema_version=version)


@pytest.mark.exercise
def test_real_http_recovery_and_physical_lost_response(exercise):
    service = sim.TicketService(
        {
            "GET /tickets/{id}": [{"status": 503}, {}],
            "POST /tickets": [{"error": "post_commit_timeout"}],
        }
    )
    server, service = sim.make_server(service)
    thread = Thread(target=server.serve_forever, daemon=True)
    thread.start()
    try:
        with exercise.IntegrationClient(
            f"http://127.0.0.1:{server.server_port}",
            "course-write-token",
            idempotency_supported=True,
            timeouts={"read": 0.05},
            base=0,
            cap=0,
        ) as sdk:
            assert sdk.get_ticket("1")["id"] == "1"
            assert (
                sdk.create_ticket("Physical lost response", key="physical-1")["title"]
                == "Physical lost response"
            )
            assert sdk.metrics["retries"] == 2
        assert service.calls == 4 and service.side_effects == 1
    finally:
        server.shutdown()
        server.server_close()
        thread.join(timeout=2)


@pytest.mark.exercise
def test_real_http_single_attempt_read_timeout(exercise):
    service = sim.TicketService({"GET /tickets/{id}": [{"delay": 0.2}]})
    server, service = sim.make_server(service)
    thread = Thread(target=server.serve_forever, daemon=True)
    thread.start()
    try:
        with exercise.IntegrationClient(
            f"http://127.0.0.1:{server.server_port}",
            "course-write-token",
            max_attempts=1,
            timeouts={"read": 0.05},
        ) as sdk:
            with pytest.raises(c.LegacyTimeout):
                sdk.get_ticket("1")
        assert service.calls == 1
    finally:
        server.shutdown()
        server.server_close()
        thread.join(timeout=2)
