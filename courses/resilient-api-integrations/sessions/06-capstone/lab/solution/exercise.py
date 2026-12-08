"""One retry owner, one caller budget, explicit replay safety and bounded fields."""

from pathlib import Path
from crash_course_tools import load_module

LAB = Path(__file__).resolve().parents[1]
checkpoint = load_module(LAB / "checkpoint.py")
c = checkpoint.c


class IntegrationClient(checkpoint.Operations):
    def decode_ticket(self, value):
        if self.schema_version == 1:
            return c.ticket(value)
        if self.schema_version != 2:
            raise ValueError("Unsupported response contract")
        if not isinstance(value, dict) or "ticket_id" not in value:
            raise c.LegacyBadResponse("Version two requires ticket_id")
        if "id" in value and value["id"] != value["ticket_id"]:
            raise c.LegacyBadResponse("Ambiguous identifier fields")
        return c.ticket({**value, "id": value["ticket_id"]})

    def request_json(
        self,
        method,
        path,
        *,
        request_id=None,
        budget=5,
        decoder=None,
        params=None,
        json=None,
        headers=None,
        replay_safe=False,
        route=None,
    ):
        trace = c.request_id(request_id)
        duration_budget = c.positive(budget, "budget")
        if self.http.is_closed:
            raise c.LegacyUnavailable("Client is closed", request_id=trace)
        if not isinstance(method, str) or not method.strip():
            raise ValueError("A method is required")
        method = method.strip().upper()
        route = route or ("/tickets" if path == "/tickets" else "/tickets/{id}")
        c.relative_path(path)
        c.outgoing_headers(trace, headers)
        start = self.clock()
        policy_events = []
        attempts = []
        response = None
        error = None
        value = None
        self.metrics["operations"] += 1

        def send(*, timeout):
            began = self.clock()
            status = None
            quota = {}
            try:
                reply = self.send_raw(
                    method,
                    path,
                    timeout=timeout,
                    request_id=trace,
                    params=params,
                    json=json,
                    headers=headers,
                )
                status = reply.status_code
                quota = {
                    "quota_remaining": reply.headers.get("RateLimit-Remaining"),
                    "quota_reset": reply.headers.get("RateLimit-Reset"),
                }
                return reply
            finally:
                attempts.append(
                    {
                        "duration": max(0, self.clock() - began),
                        "status": status,
                        **quota,
                    }
                )
                self.metrics["requests"] += 1
                key = str(status // 100) + "xx" if status is not None else "transport"
                self.metrics["status_classes"][key] = (
                    self.metrics["status_classes"].get(key, 0) + 1
                )

        try:
            remaining = duration_budget - (self.clock() - start)
            if remaining <= 0:
                raise c.LegacyBudgetExceeded("No operation budget remains")
            response = checkpoint.rate.call_with_hints(
                send,
                method=method,
                replay_safe=replay_safe,
                max_attempts=self.max_attempts,
                budget=remaining,
                attempt_timeout=self.attempt_timeout,
                uniform=self.uniform,
                base=self.base,
                cap=self.cap,
                clock=self.clock,
                sleep=getattr(self.clock, "sleep", __import__("time").sleep),
                wall_clock=self.wall_clock,
                events=policy_events,
            )
            value = c.json_object(response)
            if decoder is not None:
                value = decoder(value)
            if self.clock() - start >= duration_budget:
                raise c.LegacyBudgetExceeded("Response validation exceeded the budget")
        except c.retry.RetryFailure as failure:
            error = checkpoint.writes.final_error(
                failure, policy_events, request_id=trace
            )
            error.attempts = len(attempts)
        except c.LegacyError as failure:
            error = failure
            error.attempts = len(attempts)
            error.request_id = trace
            if response is not None:
                error.status = response.status_code
        elapsed = max(0, self.clock() - start)
        for index, attempt in enumerate(attempts):
            event = (
                policy_events[index]
                if index < len(policy_events)
                else {
                    "attempt": index + 1,
                    "category": "transport",
                    "outcome": "stop",
                    "delay": 0,
                }
            )
            self.events.append(
                checkpoint.writes.event_record(
                    {
                        **attempt,
                        **event,
                        "kind": "attempt",
                        "service": "ticket-service",
                        "method": method,
                        "route": route,
                        "request_id": trace,
                    }
                )
            )
        self.metrics["retries"] += max(0, len(attempts) - 1)
        self.metrics["latency_seconds"].append(elapsed)
        if error:
            self.metrics["failures"] += 1
        self.events.append(
            checkpoint.writes.event_record(
                {
                    "kind": "final",
                    "service": "ticket-service",
                    "method": method,
                    "route": route,
                    "request_id": trace,
                    "status": error.status if error else response.status_code,
                    "attempt": len(attempts),
                    "delay": 0,
                    "duration": elapsed,
                    "category": error.category if error else "response",
                    "outcome": "failure" if error else "success",
                }
            )
        )
        if error:
            raise error from None
        return value
