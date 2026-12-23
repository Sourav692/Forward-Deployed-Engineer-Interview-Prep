"""Fictional service and validation infrastructure shared by independent notebooks.

Current exercises are defined in the notebook namespace. Previously taught code
is exported to checkpoints by export_checkpoints.py, never selected as a fallback.
"""

from pathlib import Path

from crash_course_tools import find_repo, load_module
from . import contracts as c

COURSE = find_repo(Path(__file__)) / "courses/resilient-api-integrations"
service = load_module(COURSE / "simulator.py")
TicketService = service.TicketService
FakeClock = c.FakeClock


def scripted(sequence, clock):
    """Return a one-attempt sender and its observed timeout allocations."""
    import httpx

    rows = iter(sequence)
    calls = []

    def send(*, timeout):
        calls.append(timeout)
        row = next(rows)
        clock.advance(row.get("elapsed", 0))
        if row.get("error"):
            error = {
                "read_timeout": httpx.ReadTimeout,
                "connect_timeout": httpx.ConnectTimeout,
                "connect_error": httpx.ConnectError,
                "write_timeout": httpx.WriteTimeout,
            }[row["error"]]
            raise error("Fictional transport failure")
        return httpx.Response(row.get("status", 200), headers=row.get("headers", {}))

    return send, calls


def physical_timeout_probe():
    """Observe a real read timeout, always closing the client and owned server."""
    from threading import Thread
    import httpx

    target = TicketService({"GET /tickets/{id}": [{"delay": 0.2}]})
    server, _ = service.make_server(target)
    thread = Thread(target=server.serve_forever, daemon=True)
    thread.start()
    try:
        with httpx.Client(
            base_url=f"http://127.0.0.1:{server.server_port}",
            headers={"Authorization": "Bearer course-read-token"},
            trust_env=False,
        ) as client:
            try:
                client.get("/tickets/1", timeout=0.03)
            except httpx.ReadTimeout:
                return {"observed": "ReadTimeout", "calls": target.calls}
            raise AssertionError("Expected the delayed socket response to time out")
    finally:
        server.shutdown()
        server.server_close()
        thread.join(timeout=2)
