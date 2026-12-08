"""R04 extends the same owner without changing R03's default hint handoff."""
import httpx
import pytest
from pathlib import Path
from crash_course_tools import load_module
FakeClock = load_module(Path(__file__).resolve().parents[1] / "scenarios.py").FakeClock


@pytest.mark.exercise
def test_optional_hint_hook_uses_existing_owner(exercise):
    clock = FakeClock()
    calls = []
    events = []
    def send(*, timeout):
        calls.append(timeout)
        return httpx.Response(429, headers={"Retry-After": "2"}) if len(calls) == 1 else httpx.Response(200)
    response = exercise.call_with_retry(send, hint_delay=lambda response: 2, budget=3,
        clock=clock, sleep=clock.sleep, events=events)
    assert response.status_code == 200 and len(calls) == 2 and clock.waits == [2]
    assert [event["outcome"] for event in events] == ["retry", "success"]


@pytest.mark.exercise
@pytest.mark.parametrize("delay", [-1, float("nan"), None])
def test_invalid_hook_stops_without_wait(exercise, delay):
    clock = FakeClock()
    with pytest.raises(exercise.RetryAfterRequired):
        exercise.call_with_retry(lambda **kw: httpx.Response(429, headers={"Retry-After": "bad"}),
            hint_delay=lambda response: delay, clock=clock, sleep=clock.sleep)
    assert clock.waits == []


@pytest.mark.exercise
def test_hook_does_not_run_after_last_attempt_or_unsafe_write(exercise):
    def forbidden(response):
        pytest.fail("No wait should be calculated")
    send = lambda **kw: httpx.Response(503, headers={"Retry-After": "2"})
    with pytest.raises(exercise.RetryExhausted):
        exercise.call_with_retry(send, max_attempts=1, hint_delay=forbidden)
    with pytest.raises(exercise.UnsafeReplay):
        exercise.call_with_retry(send, method="POST", hint_delay=forbidden)
