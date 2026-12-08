"""Combined project glue. Complete the three interface decisions.

Read README.md first. Keep the R06 client, I06 pipeline and D04 assistant
unchanged; this file is the only place the three courses meet.
"""

DETAIL_FIELDS = ("description", "created", "updated", "visibility")


def decode_detail(value, core):
    """Return `core` (already-validated id, title, status) plus the text detail fields.

    Reject a present detail field that is not text with ValueError. Omit absent ones.
    """
    raise NotImplementedError("Extend the canonical ticket with its detail fields")


def to_source_record(ticket, policy):
    """Map a ticket to the `tickets` source fields in fixtures/contract.json.

    Take tenant and access from `policy`. An unmapped visibility must not
    receive any default access. Omit fields whose value is None.
    """
    raise NotImplementedError("Map a ticket to an ingestion source record")


def derive_corpus(chunks, *, tenant, scope):
    """Return the single-line chunk texts the given tenant and ACL scope may read."""
    raise NotImplementedError("Derive the assistant corpus from published chunks")
