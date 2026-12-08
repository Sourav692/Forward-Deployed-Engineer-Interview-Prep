import importlib.util
from pathlib import Path
from threading import Thread

import httpx
import pytest


def local_module(name):
    path = Path(__file__).resolve().parents[1] / f"{name}.py"
    spec = importlib.util.spec_from_file_location(f"retry_lab_{name}", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def run(exercise, sequence, **options):
    support = local_module("scenarios")
    clock = support.FakeClock()
    sender = support.ScriptedSender(sequence, clock)
    events = []
    result = exercise.call_with_retry(sender, clock=clock, sleep=clock.sleep,
                                      uniform=lambda low, high: high / 2, events=events, **options)
    return result, sender, clock, events


@pytest.mark.smoke
def test_single_success(exercise):
    result, sender, _, _ = run(exercise, [{"status": 200}])
    assert result.status_code == 200
    assert len(sender.calls) == 1


@pytest.mark.exercise
def test_recovery_and_trace(exercise):
    result, sender, clock, events = run(exercise, [{"status": 503}, {"status": 503}, {"status": 200}])
    assert result.status_code == 200
    assert len(sender.calls) == 3
    assert clock.waits == [0.125, 0.25]
    assert [e["outcome"] for e in events] == ["retry", "retry", "success"]


@pytest.mark.exercise
@pytest.mark.parametrize("status", [408, 429, 502, 503, 504])
def test_selected_transient_statuses(exercise, status):
    result, sender, _, _ = run(exercise, [{"status": status}, {"status": 200}])
    assert result.status_code == 200 and len(sender.calls) == 2


@pytest.mark.exercise
def test_changed_attempt_and_cap_requirement(exercise):
    result, sender, clock, _ = run(exercise, [{"status": 503}] * 4 + [{"status": 200}],
                                   max_attempts=5, base=0.1, cap=0.2)
    assert result.status_code == 200 and len(sender.calls) == 5
    assert clock.waits == [0.05, 0.1, 0.1, 0.1]


@pytest.mark.exercise
def test_zero_base_has_no_growth_loop(exercise):
    assert exercise.jitter_delay(10**12, base=0, uniform=lambda a, b: b) == 0


@pytest.mark.exercise
@pytest.mark.parametrize("status", [400, 401, 403, 404, 500])
def test_permanent_failure(exercise, status):
    with pytest.raises(exercise.PermanentFailure) as error:
        run(exercise, [{"status": status}, {"status": 200}])
    assert error.value.attempts == 1


@pytest.mark.exercise
def test_no_wait_after_last_attempt(exercise):
    support = local_module("scenarios")
    clock = support.FakeClock()
    sender = support.ScriptedSender([{"status": 503}] * 3, clock)
    with pytest.raises(exercise.RetryExhausted) as error:
        exercise.call_with_retry(sender, clock=clock, sleep=clock.sleep, uniform=lambda a, b: b)
    assert error.value.attempts == 3
    assert clock.waits == [0.25, 0.5]


@pytest.mark.exercise
@pytest.mark.parametrize("signal", [{"status": 503}, {"error": "read_timeout"}])
def test_unsafe_write_is_not_replayed(exercise, signal):
    with pytest.raises(exercise.UnsafeReplay) as error:
        run(exercise, [signal, {"status": 200}], method="POST")
    assert error.value.attempts == 1


@pytest.mark.exercise
def test_explicit_service_replay_contract(exercise):
    result, sender, _, _ = run(exercise, [{"status": 503}, {"status": 200}], method="POST", replay_safe=True)
    assert result.status_code == 200 and len(sender.calls) == 2


@pytest.mark.exercise
def test_wait_cannot_consume_remaining_budget(exercise):
    with pytest.raises(exercise.BudgetExceeded) as error:
        run(exercise, [{"status": 503}, {"status": 200}], budget=0.1)
    assert error.value.attempts == 1


@pytest.mark.exercise
def test_late_success_rejected(exercise):
    with pytest.raises(exercise.BudgetExceeded):
        run(exercise, [{"status": 200, "elapsed": 2}], budget=1)


@pytest.mark.exercise
def test_remaining_budget_clamps_attempt_timeout(exercise):
    _, sender, _, _ = run(exercise, [{"status": 503, "elapsed": 0.4}, {"status": 200}], budget=1, attempt_timeout=5)
    assert sender.calls == pytest.approx([1, 0.475])


@pytest.mark.exercise
@pytest.mark.parametrize("signal", ["read_timeout", "connect_timeout"])
def test_selected_timeouts_recover(exercise, signal):
    result, sender, _, _ = run(exercise, [{"error": signal}, {"status": 200}])
    assert result.status_code == 200 and len(sender.calls) == 2


@pytest.mark.exercise
def test_other_transport_failure_not_assumed_transient(exercise):
    with pytest.raises(exercise.PermanentFailure):
        run(exercise, [{"error": "connect_error"}])


@pytest.mark.exercise
@pytest.mark.parametrize("status", [429, 503])
def test_retry_after_is_not_ignored(exercise, status):
    with pytest.raises(exercise.RetryAfterRequired):
        run(exercise, [{"status": status, "headers": {"Retry-After": "2"}}])


@pytest.mark.exercise
@pytest.mark.parametrize("attempt,ceiling", [(1, 0.25), (2, 0.5), (5, 4), (100, 4)])
def test_full_jitter_bounds(exercise, attempt, ceiling):
    assert exercise.jitter_delay(attempt, uniform=lambda a, b: a) == 0
    assert exercise.jitter_delay(attempt, uniform=lambda a, b: b) == ceiling


@pytest.mark.exercise
@pytest.mark.parametrize("options", [{"max_attempts": 0}, {"max_attempts": True}, {"budget": 0}, {"budget": float("nan")}, {"cap": -1}])
def test_invalid_policy(exercise, options):
    with pytest.raises(ValueError):
        run(exercise, [{"status": 200}], **options)


@pytest.mark.exercise
def test_real_local_http(exercise):
    simulator = local_module("simulator")
    server, state = simulator.make_server(0)
    thread = Thread(target=server.serve_forever, daemon=True)
    thread.start()
    try:
        with httpx.Client(base_url=f"http://127.0.0.1:{server.server_port}", trust_env=False) as client:
            response = exercise.call_with_retry(lambda *, timeout: client.get("/tickets/1", timeout=timeout), sleep=lambda _: None)
        assert response.status_code == 200 and state["calls"] == 3
    finally:
        server.shutdown()
        server.server_close()
        thread.join(timeout=2)
