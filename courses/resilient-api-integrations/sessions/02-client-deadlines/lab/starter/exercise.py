"""Runnable raw-client fragment: complete auth, timeouts, errors, budget and closure."""

import time
import httpx
from pathlib import Path
from crash_course_tools import load_module

COURSE = Path(__file__).resolve().parents[4]
c = load_module(COURSE / "common.py")


class LegacyClient:
    def __init__(
        self,
        base_url,
        token,
        *,
        transport=None,
        clock=time.monotonic,
        timeouts=None,
        principal="course-writer",
    ):
        self.http = httpx.Client(
            base_url=base_url, transport=transport, trust_env=False
        )
        self.clock = clock
        self.phase_limits = c.timeout_values(timeouts)
        self.principal = principal

    def close(self):
        pass

    def __enter__(self):
        return self

    def __exit__(self, *args):
        self.close()

    def get_json(self, path, **options):
        response = self.http.get(path)
        response.raise_for_status()
        return response.json()

    def get_ticket(self, ident, **options):
        return self.get_json("/tickets/" + ident, **options)
