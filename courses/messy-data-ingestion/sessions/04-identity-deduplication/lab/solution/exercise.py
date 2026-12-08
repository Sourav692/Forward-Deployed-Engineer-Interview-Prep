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
    tenant, acl = scope(record)
    source = record.get("source_system")
    if not isinstance(source, str) or not source.strip():
        raise ContractError("source_system is required")
    text = normalize_text(record.get("text"))
    title = record.get("title", "")
    if not isinstance(title, str):
        raise ContractError("title must be a string")
    source_id = record.get("source_record_id")
    if source_id is not None and (not isinstance(source_id, str) or not source_id.strip()):
        raise ContractError("provided source_record_id must be a nonempty string")
    key = {"tenant": tenant, "acl": acl, "source": source}
    if source_id is not None:
        key["source_id"] = source_id
    else:
        key["fallback"] = [unicodedata.normalize("NFC", title).strip(), text]
    doc_id = fingerprint(key)
    content_hash = hashlib.sha256(text.encode("utf-8")).hexdigest()
    return doc_id, fingerprint([doc_id, unicodedata.normalize("NFC", title).strip(), content_hash]), content_hash


def deduplicate(records, *, similarity_threshold=0.8):
    """Retain every distinct revision and report candidates without merging them.

    Input is the validated I03 checkpoint. Any missing access contract fails the
    batch before output; quarantine handling is taught separately in I05.
    """
    if not 0 <= similarity_threshold <= 1:
        raise ValueError("similarity_threshold must be between zero and one")
    prepared = []
    for index, record in enumerate(records):
        doc_id, revision_id, content_hash = identity(record)
        uri = record.get("source_uri")
        if not isinstance(uri, str) or not uri.strip():
            raise ContractError("source_uri is required for lineage")
        document = deepcopy(record)
        document.update(doc_id=doc_id, revision_id=revision_id, content_hash=content_hash,
                        text=normalize_text(record["text"]), acl=list(scope(record)[1]))
        prepared.append((doc_id, revision_id, uri, index, document))
    canonical = {}
    duplicates = []
    for doc_id, revision_id, uri, index, document in sorted(prepared, key=lambda item: item[:4]):
        if revision_id not in canonical:
            canonical[revision_id] = document
        else:
            duplicates.append({"input_index": index, "source_uri": uri, "canonical_doc_id": doc_id,
                               "canonical_revision_id": revision_id,
                               "canonical_source_uri": canonical[revision_id]["source_uri"],
                               "input_metadata": {key: deepcopy(document[key]) for key in
                                                  ("source_system", "source_record_id", "tenant", "acl", "created_at", "updated_at")
                                                  if key in document}})
    documents = sorted(canonical.values(), key=lambda doc: (doc["doc_id"], doc["revision_id"]))
    candidates = []
    for i, left in enumerate(documents):
        for right in documents[i + 1:]:
            if scope(left) != scope(right) or left["source_system"] != right["source_system"]:
                continue
            if left["doc_id"] == right["doc_id"]:
                continue  # Already known revisions of the same business document.
            a = set(re.findall(r"\w+", left["text"].lower()))
            b = set(re.findall(r"\w+", right["text"].lower()))
            exact_content = left["content_hash"] == right["content_hash"]
            similarity = 1.0 if exact_content else (len(a & b) / len(a | b) if a | b else 0.0)
            if similarity >= similarity_threshold:
                candidates.append({"left_revision_id": left["revision_id"], "right_revision_id": right["revision_id"],
                                   "similarity": similarity, "reason": "content_match" if exact_content else "near_duplicate"})
    summary = {"read": len(prepared), "accepted": len(documents), "duplicate": len(duplicates)}
    assert summary["read"] == summary["accepted"] + summary["duplicate"]
    return {"documents": documents, "duplicates": duplicates, "review_candidates": candidates, "summary": summary}
