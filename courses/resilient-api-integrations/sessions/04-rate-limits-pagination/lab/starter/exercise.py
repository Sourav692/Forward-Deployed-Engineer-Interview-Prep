"""Complete hint parsing and replace one-page output with resumable state."""

import json
import time
from pathlib import Path
from crash_course_tools import load_module

COURSE = Path(__file__).resolve().parents[4]
c = load_module(COURSE / "common.py")


def parse_retry_after(value, *, now):
    return float(value) if value else None


def call_with_hints(send, *, wall_clock=time.time, **options):
    """The existing R03 loop owns attempts and sleeps; only hint parsing is added."""
    return c.retry.call_with_retry(
        send,
        hint_delay=lambda response: parse_retry_after(
            response.headers["Retry-After"], now=wall_clock()
        ),
        **options,
    )


def collect_pages(fetch_page, state_path, *, scope="course-reader", max_pages=100):
    data = fetch_page(None)
    Path(state_path).parent.mkdir(parents=True, exist_ok=True)
    Path(state_path).write_text(json.dumps(data["items"]))
    return data["items"]
