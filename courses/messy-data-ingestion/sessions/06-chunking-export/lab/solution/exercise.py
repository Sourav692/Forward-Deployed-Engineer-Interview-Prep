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
    """Prefer paragraph/heading boundaries, then whitespace, then hard character cuts.

    Overlap is measured in Unicode characters. Start/end offsets retain every
    character of canonical text, including whitespace, without relying on joins.
    """
    if (
        type(size) is not int
        or size < 1
        or type(overlap) is not int
        or not 0 <= overlap < size
    ):
        raise ValueError(
            "Use a positive integer size and overlap from zero through size minus one"
        )
    if not isinstance(policy, str) or not policy:
        raise ValueError("A chunking policy identifier is required")
    required = {
        "doc_id",
        "revision_id",
        "title",
        "text",
        "source_uri",
        "created_at",
        "updated_at",
        "ingested_at",
        "source_system",
        "source_record_id",
        "record_type",
        "tenant",
        "acl",
        "content_hash",
        "pipeline_version",
    }
    if required - set(document):
        raise ValueError("Canonical document metadata is incomplete")
    c.identity.scope(document)
    expected = c.identity.identity(document)
    if (
        document["doc_id"],
        document["revision_id"],
        document["content_hash"],
    ) != expected:
        raise ValueError("Document identity or content fingerprint is inconsistent")
    text = document["text"]
    policy_id = c.identity.fingerprint(
        {"policy": policy, "size": size, "overlap": overlap}
    )
    headings = {match.start() for match in re.finditer(r"^#{1,6} ", text, re.MULTILINE)}
    preferred = {
        match.end()
        for match in re.finditer(r"\n\n+", text)
        if not re.match(r"^#{1,6} ", text[: match.end()].rstrip("\n").split("\n")[-1])
    }
    chunks = []
    start = 0
    while start < len(text):
        end = min(start + size, len(text))
        if end < len(text):
            boundaries = [point for point in headings if start + overlap < point <= end]
            if not boundaries:
                boundaries = [
                    point for point in preferred if start + overlap < point <= end
                ]
            if boundaries:
                end = max(boundaries)
            else:
                whitespace = [
                    match.end() + start
                    for match in re.finditer(r"\s", text[start:end])
                    if match.end() > overlap
                ]
                if whitespace:
                    end = max(whitespace)
        index = len(chunks)
        body = text[start:end]
        row = deepcopy(document)
        row.update(
            chunk_id=c.identity.fingerprint(
                [document["revision_id"], policy_id, index, body]
            ),
            chunk_index=index,
            text=body,
            start=start,
            end=end,
            chunking_policy_id=policy_id,
            chunk_content_hash=hashlib.sha256(body.encode()).hexdigest(),
        )
        chunks.append(row)
        if end == len(text):
            break
        start = end - overlap
    return chunks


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
    inbox, output = Path(inbox).resolve(), Path(output).resolve()
    if not inbox.is_dir():
        raise ValueError("Input must be an existing directory")
    if output == inbox or inbox in output.parents:
        raise ValueError("Output must be outside the immutable input directory")
    # Validate chunk configuration even when every input will be quarantined.
    if (
        type(size) is not int
        or size < 1
        or type(overlap) is not int
        or not 0 <= overlap < size
    ):
        raise ValueError("Invalid chunk size or overlap")
    contract_path = (
        c.COURSE / "corpus/contract.json"
        if contract_path is None
        else Path(contract_path)
    )
    contract = json.loads(contract_path.read_text())
    questions = checkpoint.schema.review_contract(contract)
    if questions:
        raise ValueError(
            "Source contract has unresolved decisions: " + "; ".join(questions)
        )
    before = c.hashes(inbox)
    previous = checkpoint.publish.read_previous(output)
    result = checkpoint.publish.process(
        c.parse.read_directory(inbox),
        contract,
        previous=previous,
        ingested_at=ingested_at,
    )
    result["input_manifest"] = [
        {"source_file": name, "sha256": digest}
        for name, digest in sorted(before.items())
    ]
    result["summary"]["unverified_input_files"] = sum(
        digest is None for digest in before.values()
    )
    result["chunks"] = [
        row
        for doc in result["documents"]
        for row in chunk_document(doc, size=size, overlap=overlap)
    ]
    result["summary"]["chunks"] = len(result["chunks"])
    result["summary"]["chunking"] = {
        "policy": "chars-v1",
        "size": size,
        "overlap": overlap,
    }
    if before != c.hashes(inbox):
        raise RuntimeError("Input changed during the run; no snapshot was published")
    run = checkpoint.publish.publish(result, output, fail_after=fail_after)
    status = (
        3
        if result["summary"]["quarantined"]
        or result["summary"]["failed_files"]
        or result["summary"]["unverified_input_files"]
        else 0
    )
    return {"run": str(run), "summary": result["summary"], "exit_code": status}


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
