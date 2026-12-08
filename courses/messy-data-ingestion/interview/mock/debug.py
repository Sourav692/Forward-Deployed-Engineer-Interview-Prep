"""Probe cross-tenant and same-tenant/different-ACL exporter variants."""

import argparse
from copy import deepcopy
import json
from pathlib import Path
from crash_course_tools import load_module

HERE = Path(__file__).resolve().parent
review = load_module(HERE.parent / "code-review/probe.py")


def observe(candidate, variant):
    documents = review.documents()
    if variant == "b":
        documents[1]["tenant"] = "alpha"
        documents[1]["acl"] = ["restricted-reviewers"]
        row = documents[1]
        row["doc_id"], row["revision_id"], row["content_hash"] = review.c.identity.identity(row)
    before = deepcopy(documents)
    rows = load_module(candidate).prepare_rows(documents)
    required = set(before[0]) | {"chunk_id", "chunking_policy_id", "chunk_content_hash", "start", "end"}
    by_id = {row["doc_id"]: row for row in before}
    preserved = len(rows) == 2 and {row.get("doc_id") for row in rows} == set(by_id)
    for row in rows:
        parent = by_id.get(row.get("doc_id"))
        preserved = preserved and parent is not None and required.issubset(row)
        if parent is not None:
            preserved = preserved and all(row.get(key) == value for key, value in parent.items())
    passed = bool(preserved and documents == before and len({row.get("chunk_id") for row in rows}) == 2)
    return {"variant": variant, "input_documents": 2, "output_rows": len(rows), "scope_and_metadata_preserved": bool(preserved), "input_unchanged": documents == before, "pass": passed}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--variant", choices=["a", "b"], default="a")
    parser.add_argument("--candidate", type=Path, default=HERE.parent / "code-review/bad_export.py")
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    observed = observe(args.candidate.resolve(), args.variant)
    print(json.dumps(observed, indent=2))
    raise SystemExit(1 if args.check and not observed["pass"] else 0)
