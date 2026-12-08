"""Reference glue for the combined project: three explicit interface decisions."""

DETAIL_FIELDS = ("description", "created", "updated", "visibility")


def decode_detail(value, core):
    """Extend the canonical ticket with detail fields without loosening the core contract.

    `core` is the output of the R06 decoder, which already validated id, title
    and status. Detail fields stay as received text; ingestion validates them.
    """
    detail = dict(core)
    for name in DETAIL_FIELDS:
        item = value.get(name)
        if item is not None and not isinstance(item, str):
            raise ValueError(f"{name} must be text when present")
        if item is not None:
            detail[name] = item
    return detail


def to_source_record(ticket, policy):
    """Map one ticket to the ingestion source shape declared in fixtures/contract.json.

    Access comes only from the declared visibility policy. An unknown or missing
    visibility leaves `acl` absent so ingestion quarantines the record; it is
    never widened to a default scope.
    """
    record = {
        "ticket_id": ticket["id"],
        "subject": ticket["title"],
        "description": ticket.get("description"),
        "created": ticket.get("created"),
        "updated": ticket.get("updated"),
        "type": "ticket",
        "tenant": policy["tenant"],
        "status": ticket["status"],
    }
    acl = policy["visibility_acl"].get(ticket.get("visibility"))
    if acl is not None:
        record["acl"] = list(acl)
    return {key: value for key, value in record.items() if value is not None}


def derive_corpus(chunks, *, tenant, scope):
    """Return one line per chunk that this reader scope may see.

    The D04 assistant reads one fact per line and has no caller identity, so the
    corpus itself is the access boundary: filter by tenant and ACL here.
    """
    lines = []
    for row in chunks:
        if row.get("tenant") != tenant or scope not in (row.get("acl") or []):
            continue
        line = " ".join(row["text"].split())
        if line and line not in lines:
            lines.append(line)
    return lines
