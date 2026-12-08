"""Identity and exact duplicates stay inside declared source/access boundaries."""

from copy import deepcopy
import hashlib
import json
import re
import unicodedata


class ContractError(ValueError):
    pass


def normalize_text(text):
    if not isinstance(text, str) or not text.strip():
        raise ContractError("text must be a nonempty string")
    return unicodedata.normalize("NFC", text).replace("\r\n", "\n").replace("\r", "\n").strip("\n")


def fingerprint(value):
    encoded = json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode("utf-8")
    return hashlib.sha256(encoded).hexdigest()


def scope(record):
    if not isinstance(record, dict):
        raise ContractError("record must be an object")
    tenant = record.get("tenant")
    acl = record.get("acl")
    if not isinstance(tenant, str) or not tenant.strip():
        raise ContractError("tenant is required")
    if not isinstance(acl, list) or not acl or any(not isinstance(x, str) or not x.strip() for x in acl):
        raise ContractError("acl must explicitly name at least one access principal")
    return tenant, tuple(sorted(set(acl)))


def identity(record):
    """Independent task: derive scoped, durable document and revision identities."""
    text = normalize_text(record["text"])
    digest = hashlib.sha256(text.encode()).hexdigest()
    return digest, digest, digest


def deduplicate(records, *, similarity_threshold=0.8):
    """Runnable checkpoint that still keeps every input; implement the contract."""
    return {"documents": deepcopy(records), "duplicates": [], "review_candidates": [],
            "summary": {"read": len(records), "accepted": len(records), "duplicate": 0}}
