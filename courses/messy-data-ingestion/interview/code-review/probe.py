"""Observe scope loss and missing metadata on an explicitly selected candidate."""

import argparse
import json
from pathlib import Path
from crash_course_tools import load_module

HERE = Path(__file__).resolve().parent
c = load_module(HERE.parents[1] / "support.py")


def documents():
    rows = []
    for tenant in ["alpha", "beta"]:
        row = {
            "source_system": "review-fixture",
            "source_record_id": "one",
            "title": "Fictional procedure",
            "text": "Use the approved console to check the fictional service.",
            "tenant": tenant,
            "acl": [tenant + "-readers"],
            "source_uri": tenant + ".jsonl#record=1",
            "created_at": None,
            "updated_at": "2026-12-01T00:00:00Z",
            "ingested_at": "2026-12-08T00:00:00Z",
            "record_type": "article",
            "pipeline_version": "review-v1",
        }
        row["doc_id"], row["revision_id"], row["content_hash"] = c.identity.identity(
            row
        )
        rows.append(row)
    return rows


def observe(candidate):
    rows = load_module(candidate).prepare_rows(documents())
    required = {
        "created_at",
        "updated_at",
        "revision_id",
        "source_uri",
        "tenant",
        "acl",
        "chunking_policy_id",
    }
    return {
        "input_documents": 2,
        "output_rows": len(rows),
        "scopes": sorted({row.get("tenant", "unknown") for row in rows}),
        "metadata_complete": all(required.issubset(row) and row["acl"] for row in rows),
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--candidate", type=Path, default=HERE / "bad_export.py")
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    result = observe(args.candidate.resolve())
    print(json.dumps(result, indent=2))
    if args.check and (
        result["output_rows"] != 2
        or result["scopes"] != ["alpha", "beta"]
        or not result["metadata_complete"]
    ):
        raise SystemExit(1)
