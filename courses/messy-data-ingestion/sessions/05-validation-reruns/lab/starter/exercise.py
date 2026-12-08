"""Disjoint input outcomes and single-writer publication of complete run snapshots."""

from collections import Counter
from copy import deepcopy
import json
import os
from pathlib import Path
import re
import uuid
from crash_course_tools import load_module

LAB = Path(__file__).resolve().parents[1]
c = load_module(LAB / "checkpoint.py").c
OUTCOMES = ("new", "updated", "unchanged", "duplicate", "quarantined")


def process(items, contract, *, previous=(), ingested_at=None):
    """Independent task: account for each located record, preserve scope and retain reasons."""
    list(items)
    return {
        "documents": [],
        "duplicates": [],
        "quarantine": [],
        "file_errors": [],
        "review_candidates": [],
        "outcomes": [],
        "blank_lines": [],
        "summary": {
            "records_read": 0,
            "accepted": 0,
            "new": 0,
            "updated": 0,
            "unchanged": 0,
            "duplicate": 0,
            "quarantined": 0,
            "failed_files": 0,
            "blank_lines": 0,
        },
    }


def _write(path, value, *, lines):
    with path.open("w", encoding="utf-8") as handle:
        if lines:
            for row in value:
                handle.write(json.dumps(row, ensure_ascii=False, sort_keys=True) + "\n")
        else:
            json.dump(value, handle, ensure_ascii=False, sort_keys=True, indent=2)
            handle.write("\n")
        handle.flush()
        os.fsync(handle.fileno())


def publish(result, output, *, fail_after=None):
    """Independent task: replace this flat write with staged publication and CURRENT."""
    output = Path(output)
    output.mkdir(parents=True, exist_ok=True)
    _write(output / "documents.jsonl", result["documents"], lines=True)
    return output


def read_previous(output):
    """Read only a committed complete snapshot. Never silently reset corrupt state."""
    output = Path(output)
    current = output / "CURRENT"
    if not current.exists():
        return []
    name = json.loads(current.read_text())
    if not isinstance(name, str) or re.fullmatch(r"run-[0-9a-f]{32}", name) is None:
        raise ValueError("Invalid CURRENT pointer")
    run = output / "runs" / name
    if not (run / "COMPLETE").is_file():
        raise ValueError("CURRENT points to an incomplete run")
    return [
        json.loads(line) for line in (run / "documents.jsonl").read_text().splitlines()
    ]
