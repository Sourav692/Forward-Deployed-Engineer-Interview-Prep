"""Inspectable fictional experiments shared by notebooks and terminal runners.

Application behavior stays in the explicitly selected exercise. The earlier
reviewed R03 policy is a declared prerequisite, never a missing-file fallback.
"""

import json
from pathlib import Path
from tempfile import TemporaryDirectory

import httpx
from crash_course_tools import load_exercise, load_module

COURSE = Path(__file__).resolve().parent
c = load_module(COURSE / "common.py")
sim = load_module(COURSE / "simulator.py")


def inspect(lab, variant="starter"):
    lab = Path(lab).resolve()
    exercise = load_exercise(lab, variant=variant)
    fixture = json.loads((lab / "fixtures/scenario.json").read_text())
    session = lab.parent.name
    if session == "01-contracts":
        service = sim.TicketService(
            {"POST /tickets": [{"error": "post_commit_timeout"}]}, idempotency=False
        )
        with httpx.Client(
            base_url="http://course.local",
            transport=service.transport(),
            headers={"Authorization": "Bearer course-write-token"},
        ) as sender:
            try:
                sender.post("/tickets", json={"title": "Fictional ticket"})
            except httpx.ReadTimeout:
                observed = "read_timeout"
        return {
            "classification": exercise.classify(**fixture),
            "observed": observed,
            "lost_response_decision": exercise.classify(signal=observed, method="POST"),
            "server_effects": service.side_effects,
        }
    if session == "02-client-deadlines":
        clock = c.FakeClock()
        service = sim.TicketService()
        sdk = exercise.LegacyClient(
            "http://course.local",
            "course-write-token",
            transport=service.transport(clock),
            clock=clock,
        )
        try:
            with sdk:
                try:
                    result = sdk.get_ticket(
                        fixture["ticket_id"],
                        request_id=fixture["request_id"],
                        budget=fixture["budget"],
                    )
                except (c.LegacyError, httpx.HTTPError) as error:
                    result = {"error": type(error).__name__}
            closed = sdk.http.is_closed
        finally:
            # The observer cleans up even when the candidate has not implemented close.
            sdk.http.close()
        return {
            "result": result,
            "closed_by_candidate": closed,
            "calls": service.calls,
            "observed": service.observed,
        }
    if session == "04-rate-limits-pagination":
        pages = fixture["pages"]
        calls = []
        interrupted = False

        def fetch(cursor):
            nonlocal interrupted
            calls.append(cursor)
            if cursor is not None and not interrupted:
                interrupted = True
                raise RuntimeError("Fictional interruption after a committed page")
            return pages[0] if cursor is None else pages[1]

        with TemporaryDirectory(prefix="integration-r04-") as directory:
            state = Path(directory) / "state.json"
            try:
                first = exercise.collect_pages(fetch, state)
            except RuntimeError:
                first = "interrupted"
            saved = json.loads(state.read_text()) if state.exists() else None
            resumed = exercise.collect_pages(fetch, state)
            final = json.loads(state.read_text())
        return {
            "first_outcome": first,
            "saved_before_resume": saved,
            "resumed": resumed,
            "final_state": final,
            "fetch_cursors": calls,
            "seconds_hint": exercise.parse_retry_after("2", now=0),
        }
    if session == "05-writes-diagnostics":
        contract = exercise.write_contract(
            fixture["title"], fixture["key"], supported=fixture["supported"]
        )
        service = sim.TicketService(
            {"POST /tickets": [{"error": "post_commit_timeout"}]}
        )
        clock = c.FakeClock()
        events = []
        with httpx.Client(
            base_url="http://course.local",
            transport=service.transport(clock),
            headers={"Authorization": "Bearer course-write-token"},
        ) as sender:
            try:
                response = c.retry.call_with_retry(
                    lambda timeout: sender.post(
                        "/tickets",
                        json=contract["payload"],
                        headers=contract["headers"],
                        timeout=timeout,
                    ),
                    method="POST",
                    replay_safe=contract["replay_safe"],
                    clock=clock,
                    sleep=clock.sleep,
                    events=events,
                    uniform=lambda low, high: high / 2,
                )
                result = {"status": response.status_code}
            except c.retry.RetryFailure as failure:
                result = {
                    "error": type(
                        exercise.final_error(failure, events, request_id="r05-demo")
                    ).__name__
                }
        record = exercise.event_record(
            {
                "kind": "attempt",
                "service": "ticket-service",
                "method": "POST",
                "route": "/tickets",
                "request_id": "r05-demo",
                "attempt": 1,
                "category": "timeout",
                "outcome": "retry",
                "delay": 0.125,
                "duration": 0,
                "body": {"title": "fictional-body-sentinel"},
                "Authorization": "fictional-secret-sentinel",
            }
        )
        return {
            "result": result,
            "calls": service.calls,
            "server_effects": service.side_effects,
            "policy_events": events,
            "candidate_event": record,
            "sentinel_leaked": "sentinel" in json.dumps(record),
        }
    if session == "06-capstone":
        service = sim.TicketService(fixture)
        clock = c.FakeClock()
        results = {}
        with TemporaryDirectory(prefix="integration-r06-") as directory:
            with exercise.IntegrationClient(
                "http://course.local",
                "course-write-token",
                transport=service.transport(clock),
                clock=clock,
                uniform=lambda low, high: high / 2,
                idempotency_supported=True,
            ) as sdk:
                for name, operation in [
                    ("read", lambda: sdk.get_ticket("1", request_id="r06-read")),
                    (
                        "create",
                        lambda: sdk.create_ticket(
                            "Fictional ticket",
                            key="r06-operation",
                            request_id="r06-write",
                        ),
                    ),
                    (
                        "pages",
                        lambda: sdk.list_tickets(
                            Path(directory) / "state.json", request_id="r06-pages"
                        ),
                    ),
                ]:
                    try:
                        results[name] = operation()
                    except (c.LegacyError, httpx.HTTPError) as error:
                        results[name] = {"error": type(error).__name__}
                metrics, events = sdk.metrics, sdk.events
        return {
            "results": results,
            "calls": service.calls,
            "effects": service.side_effects,
            "waits": clock.waits,
            "metrics": metrics,
            "events": events,
        }
    raise ValueError("Use this observer for R01, R02, R04, R05 or R06")
