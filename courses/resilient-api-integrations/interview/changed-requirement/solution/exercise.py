"""Reviewer reference: translate only the explicitly versioned service envelope."""

from pathlib import Path
from crash_course_tools import load_module

c = load_module(Path(__file__).resolve().parents[3] / "common.py")


def decode_ticket(payload, *, variant):
    if variant not in {"a", "b"}:
        raise ValueError("Unknown envelope version")
    wrapper, identifier, title = ("ticket", "ticket_id", "title") if variant == "a" else ("result", "case_id", "subject")
    if not isinstance(payload, dict) or not isinstance(payload.get(wrapper), dict):
        raise c.LegacyBadResponse("Invalid ticket envelope")
    item = payload[wrapper]
    if "id" in item and item.get(identifier) != item["id"]:
        raise c.LegacyBadResponse("Conflicting ticket identifiers")
    return c.ticket({"id": item.get(identifier), "title": item.get(title), "status": item.get("status")})
