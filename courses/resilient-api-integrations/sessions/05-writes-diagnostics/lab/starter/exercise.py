"""Complete write eligibility and replace raw diagnostics with safe fields."""


def write_contract(title, key=None, *, supported=False):
    return {
        "payload": {"title": title},
        "headers": {"Idempotency-Key": key} if key else {},
        "replay_safe": True,
    }


def event_record(data):
    return dict(data)


from pathlib import Path
from crash_course_tools import load_module

COURSE = Path(__file__).resolve().parents[4]
c = load_module(COURSE / "common.py")


def final_error(failure, events, *, request_id):
    return c.LegacyUnavailable("Client failed")
