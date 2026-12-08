from pathlib import Path
import json
import httpx
import pytest
from crash_course_tools import load_module

COURSE = Path(__file__).resolve().parents[4]
c = load_module(COURSE / "common.py")
sim = load_module(COURSE / "simulator.py")

from datetime import datetime, timezone
from email.utils import format_datetime


@pytest.mark.smoke
def test_numeric_hint(exercise):
    assert exercise.parse_retry_after("2", now=1000) == 2


@pytest.mark.exercise
@pytest.mark.parametrize(
    "value,result", [(None, None), ("0", 0), (" 2 ", 2), ("0002", 2)]
)
def test_seconds_and_missing(exercise, value, result):
    assert exercise.parse_retry_after(value, now=1000) == result


@pytest.mark.exercise
def test_obsolete_asctime_date_is_gmt(exercise):
    # 784111777 is Sun, 06 Nov 1994 08:49:37 GMT (RFC 9110 section 5.6.7).
    assert exercise.parse_retry_after("Sun Nov  6 08:49:37 1994", now=784111770) == 7


@pytest.mark.exercise
@pytest.mark.parametrize("offset,result", [(2, 2), (-5, 0)])
def test_http_date_uses_wall_time(exercise, offset, result):
    value = format_datetime(
        datetime.fromtimestamp(1000 + offset, timezone.utc), usegmt=True
    )
    assert exercise.parse_retry_after(value, now=1000) == result


@pytest.mark.exercise
@pytest.mark.parametrize("value", ["", "-1", "+2", "2.5", "tomorrow", [], "NaN"])
def test_invalid_hint_stops_explicitly(exercise, value):
    with pytest.raises(ValueError):
        exercise.parse_retry_after(value, now=1000)


@pytest.mark.exercise
def test_existing_retry_owner_honors_hint_and_budget(exercise):
    for budget, expected in [(3, True), (1, False)]:
        clock = c.FakeClock()
        state = sim.TicketService(
            {"GET /tickets/{id}": [{"status": 429, "headers": {"Retry-After": "2"}}]}
        )
        with httpx.Client(
            base_url="http://course.local",
            transport=state.transport(clock),
            headers={"Authorization": "Bearer course-read-token"},
        ) as client:
            send = lambda *, timeout: client.get("/tickets/1", timeout=timeout)
            options = dict(
                clock=clock, sleep=clock.sleep, budget=budget, wall_clock=lambda: 1000
            )
            if expected:
                assert exercise.call_with_hints(send, **options).status_code == 200
                assert clock.waits == [2] and state.calls == 2
            else:
                with pytest.raises(c.retry.BudgetExceeded):
                    exercise.call_with_hints(send, **options)
                assert clock.waits == [] and state.calls == 1


def row(ident, title=None):
    return {"id": str(ident), "title": title or f"Fictional {ident}", "status": "open"}


def page(items, next_cursor, snapshot="snap-1"):
    return {"items": items, "next_cursor": next_cursor, "snapshot": snapshot}


@pytest.mark.exercise
def test_failure_resume_and_completed_no_fetch(exercise, tmp_path):
    path = tmp_path / "state.json"
    seen = []

    def interrupted(cursor):
        seen.append(cursor)
        if cursor is None:
            return page([row(1), row(2)], "next-2")
        raise c.LegacyUnavailable("Injected failure")

    with pytest.raises(c.LegacyUnavailable):
        exercise.collect_pages(interrupted, path, scope="reader")
    saved = json.loads(path.read_text())
    assert (
        saved["next_cursor"] == "next-2"
        and len(saved["records"]) == 2
        and not saved["complete"]
    )

    def resumed(cursor):
        seen.append(cursor)
        assert cursor == "next-2"
        return page([row(2), row(3)], None)

    assert [r["id"] for r in exercise.collect_pages(resumed, path, scope="reader")] == [
        "1",
        "2",
        "3",
    ]
    assert json.loads(path.read_text())["complete"] is True
    assert (
        len(
            exercise.collect_pages(
                lambda _: pytest.fail("Completed state must not refetch"),
                path,
                scope="reader",
            )
        )
        == 3
    )
    assert seen == [None, "next-2", "next-2"]


@pytest.mark.exercise
@pytest.mark.parametrize("mutation", ["snapshot", "cycle", "conflict"])
def test_bad_next_page_preserves_last_commit(exercise, tmp_path, mutation):
    path = tmp_path / "state.json"
    calls = 0
    previous = None

    def fetch(cursor):
        nonlocal calls, previous
        calls += 1
        if cursor is None:
            return page([row(1)], "next")
        previous = path.read_bytes()
        if mutation == "snapshot":
            return page([row(2)], None, "different")
        if mutation == "cycle":
            return page([row(2)], "next")
        return page([row(1, "Changed")], None)

    with pytest.raises(c.LegacyBadResponse):
        exercise.collect_pages(fetch, path)
    assert calls == 2 and path.read_bytes() == previous


@pytest.mark.exercise
def test_scope_and_corrupt_checkpoint_do_not_fetch(exercise, tmp_path):
    path = tmp_path / "state.json"
    exercise.collect_pages(lambda _: page([], None), path, scope="reader-one")
    with pytest.raises(c.LegacyBadResponse):
        exercise.collect_pages(
            lambda _: pytest.fail("Wrong scope fetched"), path, scope="reader-two"
        )
    path.write_text("not-json")
    with pytest.raises(c.LegacyBadResponse):
        exercise.collect_pages(lambda _: pytest.fail("Corrupt state fetched"), path)


@pytest.mark.exercise
def test_atomic_publish_failure_keeps_old_state(exercise, tmp_path, monkeypatch):
    path = tmp_path / "state.json"

    def initial(cursor):
        if cursor is None:
            return page([row(1)], "next")
        raise c.LegacyUnavailable("Pause after committed page")

    with pytest.raises(c.LegacyUnavailable):
        exercise.collect_pages(initial, path)
    before = path.read_bytes()

    def fail_replace(*args):
        raise OSError("Injected publish failure")

    monkeypatch.setattr(exercise.os, "replace", fail_replace)
    with pytest.raises(OSError):
        exercise.collect_pages(lambda _: page([row(2)], None), path)
    assert path.read_bytes() == before and list(tmp_path.glob("*.tmp")) == []
