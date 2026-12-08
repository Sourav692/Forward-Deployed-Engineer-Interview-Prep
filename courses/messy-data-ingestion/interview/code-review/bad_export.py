"""Unfamiliar review input. Reproduce the evidence before repairing this exporter."""

import hashlib


def prepare_rows(documents):
    seen = set()
    rows = []
    for document in documents:
        key = hashlib.sha256(document["text"].encode()).hexdigest()
        if key in seen:
            continue
        seen.add(key)
        rows.append(
            {
                "chunk_id": document["doc_id"] + ":0",
                "doc_id": document["doc_id"],
                "text": document["text"],
                "tenant": document["tenant"],
                "acl": [],
            }
        )
    return rows
