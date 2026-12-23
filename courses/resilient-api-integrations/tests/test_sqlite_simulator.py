from contextlib import closing
import sqlite3

import httpx
import pytest

from integrations_course import TicketService


def test_sqlite_keeps_posts_and_request_history_across_service_instances(tmp_path):
    path = tmp_path / "tickets.sqlite3"
    headers = {"Authorization": "Bearer course-write-token", "Idempotency-Key": "test-key"}
    service = TicketService(
        {"POST /tickets": [{"error": "post_commit_timeout"}]}, db_path=path,
    )
    with httpx.Client(
        base_url="https://tickets.test", headers=headers, transport=service.transport(),
    ) as client:
        assert client.get("/tickets/1").status_code == 200
        with pytest.raises(httpx.ReadTimeout):
            client.post("/tickets", json={"title": "SQLite test"})

    reopened = TicketService(db_path=path)
    with httpx.Client(
        base_url="https://tickets.test", headers=headers, transport=reopened.transport(),
    ) as client:
        retry = client.post("/tickets", json={"title": "SQLite test"})
        assert retry.status_code == 201
        assert retry.json()["id"] == "6"
        assert client.get("/tickets/6").json() == retry.json()
        assert client.get("/tickets/missing").status_code == 404
        page = client.get("/tickets", params={"cursor": "snap-1:3"}).json()
        assert [ticket["id"] for ticket in page["items"]] == ["4", "5"]
        assert page["next_cursor"] is None

    assert service.side_effects == 1
    assert reopened.side_effects == 0
    with closing(sqlite3.connect(path)) as db:
        assert db.execute("SELECT COUNT(*) FROM tickets").fetchone() == (6,)
        assert db.execute(
            "SELECT method, path, handler_status, fault, created_ticket_id "
            "FROM request_log ORDER BY id"
        ).fetchall() == [
            ("GET", "/tickets/1", 200, None, None),
            ("POST", "/tickets", 201, "post_commit_timeout", "6"),
            ("POST", "/tickets", 201, None, None),
            ("GET", "/tickets/6", 200, None, None),
            ("GET", "/tickets/missing", 404, None, None),
            ("GET", "/tickets", 200, None, None),
        ]
