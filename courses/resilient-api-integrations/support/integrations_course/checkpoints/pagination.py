# Generated from solutions/05_pagination.ipynb. Do not edit.

import time
from integrations_course import c

def collect_pages(fetch_page, *, budget=5, clock=time.monotonic, max_pages=100):
    """Collect one immutable snapshot in memory; fetch_page owns request recovery."""
    if type(max_pages) is not int or max_pages < 1:
        raise ValueError("max_pages must be a positive integer")
    deadline = clock() + c.positive(budget, "budget")
    cursor, snapshot = None, None
    visited, records = set(), {}
    for _ in range(max_pages):
        remaining = deadline - clock()
        if remaining <= 0:
            raise c.LegacyBudgetExceeded("No time remains for another page")
        if cursor in visited:
            raise c.LegacyBadResponse("Pagination cursor repeated")
        data = c.page(fetch_page(cursor, budget=remaining))
        if clock() >= deadline:
            raise c.LegacyBudgetExceeded("Page validation finished too late")
        if snapshot is not None and data["snapshot"] != snapshot:
            raise c.LegacyBadResponse("Snapshot changed")
        snapshot = data["snapshot"]
        for row in data["items"]:
            if row["id"] in records and records[row["id"]] != row:
                raise c.LegacyBadResponse("Conflicting record inside one snapshot")
            records[row["id"]] = row
        visited.add(cursor)
        cursor = data["next_cursor"]
        if cursor is None:
            return list(records.values())
    raise c.LegacyBadResponse("Page cap reached before completion")
