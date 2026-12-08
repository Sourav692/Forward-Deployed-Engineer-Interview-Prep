"""A physical read-timeout probe supplements injected-clock scheduling checks."""

from pathlib import Path
from threading import Thread
import pytest
from crash_course_tools import load_module

COURSE = Path(__file__).resolve().parents[4]
c = load_module(COURSE / "common.py")
sim = load_module(COURSE / "simulator.py")


@pytest.mark.exercise
def test_physical_read_timeout_and_close(exercise):
    server, service = sim.make_server(
        sim.TicketService({"GET /tickets/{id}": [{"delay": 0.2}]})
    )
    thread = Thread(target=server.serve_forever, daemon=True)
    thread.start()
    sdk = exercise.LegacyClient(
        f"http://127.0.0.1:{server.server_port}",
        "course-write-token",
        timeouts={"read": 0.05},
    )
    try:
        with sdk, pytest.raises(c.LegacyTimeout):
            sdk.get_ticket("1", budget=1)
        assert sdk.http.is_closed and service.calls == 1
    finally:
        sdk.http.close()
        server.shutdown()
        server.server_close()
        thread.join(timeout=2)
