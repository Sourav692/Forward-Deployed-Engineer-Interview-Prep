# Generated from solutions/08_resumable_checkpoints.ipynb. Do not edit.

import json
import os
import tempfile
from pathlib import Path
from integrations_course import c

def collect_pages(fetch_page, state_path, *, scope="course-reader", max_pages=100):
    if not isinstance(max_pages, int) or isinstance(max_pages, bool) or max_pages < 1:
        raise ValueError("max_pages must be positive")
    if not isinstance(scope, str) or not scope:
        raise ValueError("scope is required")
    path = Path(state_path)
    state = {
        "version": 1,
        "scope": scope,
        "snapshot": None,
        "next_cursor": None,
        "complete": False,
        "records": [],
        "visited": [],
    }
    if path.exists():
        try:
            loaded = json.loads(path.read_text(encoding="utf-8"))
            if (
                not isinstance(loaded, dict)
                or set(loaded) != set(state)
                or type(loaded["version"]) is not int
                or loaded["version"] != 1
                or loaded["scope"] != scope
            ):
                raise ValueError()
            if (
                type(loaded["complete"]) is not bool
                or not isinstance(loaded["records"], list)
                or not isinstance(loaded["visited"], list)
            ):
                raise ValueError()
            if loaded["snapshot"] is not None and (
                not isinstance(loaded["snapshot"], str) or not loaded["snapshot"]
            ):
                raise ValueError()
            if loaded["next_cursor"] is not None and (
                not isinstance(loaded["next_cursor"], str) or not loaded["next_cursor"]
            ):
                raise ValueError()
            if any(
                value is not None and not isinstance(value, str)
                for value in loaded["visited"]
            ):
                raise ValueError()
            checked = [c.ticket(item) for item in loaded["records"]]
            if len({row["id"] for row in checked}) != len(checked):
                raise ValueError()
            if loaded["complete"] and loaded["next_cursor"] is not None:
                raise ValueError()
            if (
                loaded["complete"] or loaded["records"] or loaded["visited"]
            ) and loaded["snapshot"] is None:
                raise ValueError()
            state = loaded
        except (ValueError, TypeError, c.LegacyBadResponse):
            raise c.LegacyBadResponse("Invalid or incompatible checkpoint") from None
    for _ in range(max_pages):
        if state["complete"]:
            return state["records"]
        cursor = state["next_cursor"]
        if cursor in state["visited"]:
            raise c.LegacyBadResponse("Pagination cursor repeated")
        data = c.page(fetch_page(cursor))
        if state["snapshot"] is not None and data["snapshot"] != state["snapshot"]:
            raise c.LegacyBadResponse("Snapshot changed; start a new output explicitly")
        retained = {row["id"]: row for row in state["records"]}
        for row in data["items"]:
            if row["id"] in retained and retained[row["id"]] != row:
                raise c.LegacyBadResponse("Conflicting record inside one snapshot")
            retained[row["id"]] = row
        next_cursor = data["next_cursor"]
        visited = state["visited"] + [cursor]
        if next_cursor is not None and next_cursor in visited:
            raise c.LegacyBadResponse("Pagination cursor cycles")
        updated = {
            "version": 1,
            "scope": scope,
            "snapshot": data["snapshot"],
            "next_cursor": next_cursor,
            "complete": next_cursor is None,
            "records": list(retained.values()),
            "visited": visited,
        }
        # Single-writer contract: one atomic document carries output and checkpoint together.
        path.parent.mkdir(parents=True, exist_ok=True)
        temporary = None
        try:
            with tempfile.NamedTemporaryFile(
                mode="w",
                encoding="utf-8",
                dir=path.parent,
                prefix=path.name + ".",
                suffix=".tmp",
                delete=False,
            ) as file:
                temporary = Path(file.name)
                json.dump(updated, file, ensure_ascii=False, sort_keys=True)
                file.flush()
                os.fsync(file.fileno())
            os.replace(temporary, path)
        finally:
            if temporary is not None:
                temporary.unlink(missing_ok=True)
        state = updated
    if not state["complete"]:
        raise c.LegacyBadResponse("Page cap reached; committed state remains resumable")
    return state["records"]

def collect_resumed(client, collector, state_path, *, scope, page_size=2, budget=5):
    if type(page_size) is not int or not 1 <= page_size <= 3:
        raise ValueError("Page size must be 1 through 3")
    deadline = client.clock() + c.positive(budget, "budget")
    def fetch(cursor):
        remaining = deadline - client.clock()
        if remaining <= 0:
            raise c.LegacyBudgetExceeded("No time remains for another page")
        params = {"limit": page_size}
        if cursor is not None:
            params["cursor"] = cursor
        return client.request_json(
            "GET", "/tickets", params=params, budget=remaining,
            decoder=lambda value: c.page(value, client.decode_ticket), route="/tickets",
        )
    result = collector(fetch, state_path, scope=scope)
    if client.clock() >= deadline:
        raise c.LegacyBudgetExceeded("Collection finished too late")
    return result
