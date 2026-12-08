"""Local deterministic failure source. No network or real sleeping is needed."""

import httpx


class FakeClock:
    def __init__(self):
        self.now = 0.0
        self.waits = []

    def __call__(self):
        return self.now

    def sleep(self, delay):
        self.waits.append(delay)
        self.now += delay


class ScriptedSender:
    def __init__(self, sequence, clock):
        self.sequence = list(sequence)
        self.clock = clock
        self.calls = []

    def __call__(self, *, timeout):
        self.calls.append(timeout)
        if not self.sequence:
            raise AssertionError("The policy made an unplanned extra call")
        item = self.sequence.pop(0)
        self.clock.now += item.get("elapsed", 0)
        request = httpx.Request("GET", "http://local.invalid/tickets/1")
        if item.get("error") == "read_timeout":
            raise httpx.ReadTimeout("Scripted timeout", request=request)
        if item.get("error") == "connect_timeout":
            raise httpx.ConnectTimeout("Scripted timeout", request=request)
        if item.get("error") == "connect_error":
            raise httpx.ConnectError("Scripted permanent transport problem", request=request)
        return httpx.Response(item["status"], headers=item.get("headers", {}), json={"ticket": "fictional-1"}, request=request)
