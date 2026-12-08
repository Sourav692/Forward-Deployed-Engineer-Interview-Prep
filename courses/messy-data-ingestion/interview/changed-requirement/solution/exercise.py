"""Reviewer reference for explicit source migrations with closed access defaults."""

from copy import deepcopy


def principals(value):
    if not isinstance(value, list) or not value or any(not isinstance(item, str) or not item.strip() for item in value):
        raise ValueError("Unknown access scope")
    return sorted(set(value))


def adapt(record, *, variant):
    if variant not in {"a", "b"}:
        raise ValueError("Unknown source version")
    if not isinstance(record, dict):
        raise ValueError("Expected a source record")
    changed = deepcopy(record)
    text_alias, acl_alias = ("body", "access_groups") if variant == "a" else ("content", "readers")
    text = changed.pop(text_alias, None)
    if not isinstance(text, str) or not text.strip():
        raise ValueError("Missing migrated text")
    if "text" in changed and changed["text"] != text:
        raise ValueError("Conflicting text aliases")
    access = changed.pop(acl_alias, None)
    if variant == "b":
        if not isinstance(access, str):
            raise ValueError("Invalid readers encoding")
        access = [item.strip() for item in access.split("|")]
    access = principals(access)
    if "acl" in changed and principals(changed["acl"]) != access:
        raise ValueError("Conflicting access aliases")
    changed["text"], changed["acl"] = text, access
    return changed
