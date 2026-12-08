"""Reproducible character chunks and an independently selected ingestion CLI."""

import argparse
from copy import deepcopy
import hashlib
import json
from pathlib import Path
import re
import sys
from crash_course_tools import load_module

LAB = Path(__file__).resolve().parents[1]
checkpoint = load_module(LAB / "checkpoint.py")
c = checkpoint.c


def chunk_document(document, *, size=180, overlap=30, policy="chars-v1"):
    """Independent task: replace this adapted source fragment with bounded revision-aware chunks."""
    return [
        {
            "chunk_id": f"{document['doc_id']}:0",
            "doc_id": document["doc_id"],
            "chunk_index": 0,
            "text": document["text"],
            "title": document.get("title"),
            "source_uri": document.get("source_uri"),
            "acl": document.get("acl", []),
            "content_hash": document["content_hash"],
        }
    ]


def run_pipeline(
    inbox,
    output,
    *,
    contract_path=None,
    size=180,
    overlap=30,
    ingested_at=None,
    fail_after=None,
):
    """Independent task: add previous state, immutable-input evidence and defined exit outcomes."""
    contract_path = (
        c.COURSE / "corpus/contract.json"
        if contract_path is None
        else Path(contract_path)
    )
    contract = json.loads(contract_path.read_text())
    result = checkpoint.publish.process(
        c.parse.read_directory(inbox), contract, ingested_at=ingested_at
    )
    result["chunks"] = [
        row
        for doc in result["documents"]
        for row in chunk_document(doc, size=size, overlap=overlap)
    ]
    run = checkpoint.publish.publish(result, output, fail_after=fail_after)
    return {"run": str(run), "summary": result["summary"], "exit_code": 0}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("inbox", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--contract", type=Path)
    parser.add_argument("--size", type=int, default=180)
    parser.add_argument("--overlap", type=int, default=30)
    args = parser.parse_args(argv)
    try:
        result = run_pipeline(
            args.inbox,
            args.output,
            contract_path=args.contract,
            size=args.size,
            overlap=args.overlap,
        )
    except (OSError, ValueError, RuntimeError) as error:
        print(f"Run failed: {error}", file=sys.stderr)
        return 1
    print(json.dumps(result, indent=2, sort_keys=True))
    return result["exit_code"]
