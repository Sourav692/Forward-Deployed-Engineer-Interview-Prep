"""Supplied operation interfaces; the capstone owns final request orchestration.

These wrappers reuse already taught notebook checkpoints. They do not implement
IntegrationClient.request_json or decode_ticket, and never select learner answers.
"""

import time
import random
from integrations_course import c
from integrations_course.checkpoints import client, writes, retries as retry, pagination

class Operations(client.TicketClient):
    def __init__(
        self,
        *args,
        idempotency_supported=False,
        max_attempts=3,
        attempt_timeout=1,
        wall_clock=time.time,
        schema_version=1,
        uniform=random.uniform,
        base=0.25,
        cap=4,
        **kwargs,
    ):
        if type(schema_version) is not int or schema_version not in {1, 2}:
            raise ValueError("Unsupported response contract")
        if (
            not isinstance(max_attempts, int)
            or isinstance(max_attempts, bool)
            or max_attempts < 1
        ):
            raise ValueError("Invalid attempt limit")
        c.positive(attempt_timeout, "attempt timeout")
        retry.jitter_delay(1, base=base, cap=cap, uniform=lambda a, b: a)
        super().__init__(*args, **kwargs)
        self.uniform, self.base, self.cap = uniform, base, cap
        self.max_attempts = max_attempts
        self.attempt_timeout = c.positive(attempt_timeout, "attempt timeout")
        self.idempotency_supported = idempotency_supported is True
        self.wall_clock = wall_clock
        self.schema_version = schema_version
        self.events = []
        self.metrics = {
            "requests": 0,
            "retries": 0,
            "operations": 0,
            "failures": 0,
            "latency_seconds": [],
            "status_classes": {},
        }

    def get_ticket(self, ident, **options):
        return self.request_json(
            "GET",
            "/tickets/" + c.ticket_id(ident),
            decoder=self.decode_ticket,
            route="/tickets/{id}",
            **options,
        )

    def create_ticket(self, title, key=None, **options):
        contract = writes.write_contract(
            title, key, supported=self.idempotency_supported
        )
        return self.request_json(
            "POST",
            "/tickets",
            json=contract["payload"],
            headers=contract["headers"],
            replay_safe=contract["replay_safe"],
            decoder=self.decode_ticket,
            route="/tickets",
            **options,
        )

    def list_tickets(self, *, page_size=2, budget=5, request_id=None, max_pages=100):
        if type(page_size) is not int or not 1 <= page_size <= 3:
            raise ValueError("Page size must be 1 through 3")
        trace = c.request_id(request_id)

        def fetch(cursor, *, budget):
            params = {"limit": page_size}
            if cursor is not None:
                params["cursor"] = cursor
            return self.request_json(
                "GET", "/tickets", params=params, budget=budget, request_id=trace,
                route="/tickets", decoder=lambda value: c.page(value, self.decode_ticket),
            )

        return pagination.collect_pages(fetch, budget=budget, clock=self.clock, max_pages=max_pages)
