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
    """Classify located inputs once. New/updated compare with the previous snapshot."""
    stamp = (
        c.utc_now() if ingested_at is None else c.normalize.parse_timestamp(ingested_at)
    )
    if stamp is None:
        raise ValueError("An ingestion timestamp is required")
    prepared, quarantine, file_errors, outcomes, blanks = [], [], [], [], []
    files = set()
    previous_ids = {row["doc_id"] for row in previous}
    previous_revisions = {(row["doc_id"], row["revision_id"]) for row in previous}
    for item in items:
        files.add(item["source_file"])
        kind = item["kind"]
        if kind == "file":
            continue
        if kind == "blank":
            blanks.append(deepcopy(item))
            continue
        if kind == "file_error":
            file_errors.append(
                {
                    **deepcopy(item),
                    "pipeline_version": contract["pipeline_version"],
                    "ingested_at": stamp,
                }
            )
            continue
        reason = None
        if kind == "error":
            reason = [{"code": item["reason"]}]
        elif kind != "record":
            raise ValueError("Unknown parser item kind")
        else:
            source = contract["files"].get(item["source_file"])
            if source is None:
                reason = [{"code": "missing_source_contract"}]
            else:
                normalized = c.normalize.canonicalize(item, contract["sources"][source])
                reason = normalized["issues"]
                if not reason:
                    record = normalized["record"]
                    record.update(
                        ingested_at=stamp,
                        pipeline_version=contract["pipeline_version"],
                        source_location={
                            "file": item["source_file"],
                            "record": item["record_number"],
                            "line": item["line"],
                        },
                    )
                    prepared.append(record)
        if reason:
            rejected = {
                "source_file": item["source_file"],
                "record_number": item["record_number"],
                "line": item["line"],
                "issues": deepcopy(reason),
                "pipeline_version": contract["pipeline_version"],
                "ingested_at": stamp,
                "input": deepcopy(item.get("data", item.get("raw"))),
            }
            quarantine.append(rejected)
            outcomes.append(
                {
                    "source_uri": f"{item['source_file']}#record={item['record_number']}",
                    "outcome": "quarantined",
                }
            )
    batch = c.identity.deduplicate(prepared)
    for row in batch["documents"]:
        pair = (row["doc_id"], row["revision_id"])
        outcome = (
            "unchanged"
            if pair in previous_revisions
            else "updated"
            if row["doc_id"] in previous_ids
            else "new"
        )
        outcomes.append(
            {
                "source_uri": row["source_uri"],
                "doc_id": row["doc_id"],
                "revision_id": row["revision_id"],
                "outcome": outcome,
            }
        )
    for row in batch["duplicates"]:
        outcomes.append(
            {
                "source_uri": row["source_uri"],
                "outcome": "duplicate",
                "canonical_revision_id": row["canonical_revision_id"],
            }
        )
    counts = Counter(row["outcome"] for row in outcomes)
    summary = {key: counts[key] for key in OUTCOMES}
    summary.update(
        records_read=len(prepared) + len(quarantine),
        accepted=len(batch["documents"]),
        files=len(files),
        blank_lines=len(blanks),
        failed_files=len(file_errors),
        pipeline_version=contract["pipeline_version"],
        ingested_at=stamp,
        reasons=dict(
            sorted(
                Counter(
                    issue["code"] for row in quarantine for issue in row["issues"]
                ).items()
            )
        ),
    )
    if summary["records_read"] != sum(summary[key] for key in OUTCOMES):
        raise RuntimeError("Record accounting does not reconcile")
    if (
        summary["accepted"]
        != summary["new"] + summary["updated"] + summary["unchanged"]
    ):
        raise RuntimeError("Accepted revision accounting does not reconcile")
    return {
        "documents": batch["documents"],
        "duplicates": batch["duplicates"],
        "review_candidates": batch["review_candidates"],
        "quarantine": quarantine,
        "file_errors": file_errors,
        "blank_lines": blanks,
        "outcomes": sorted(
            outcomes, key=lambda row: (row["source_uri"], row["outcome"])
        ),
        "summary": summary,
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
    """Expose one complete run via CURRENT. Single writer, process-interruption contract."""
    output = Path(output)
    runs = output / "runs"
    runs.mkdir(parents=True, exist_ok=True)
    name = "run-" + uuid.uuid4().hex
    stage = runs / (".staging-" + name)
    stage.mkdir()
    (stage / "INCOMPLETE").write_text("Do not consume this run.\n")
    written = 0
    for key, value in sorted(result.items()):
        _write(
            stage / (key + (".json" if key == "summary" else ".jsonl")),
            value,
            lines=key != "summary",
        )
        written += 1
        if fail_after is not None and written >= fail_after:
            raise OSError("Injected publication failure")
    (stage / "COMPLETE").write_text("All run files finished.\n")
    (stage / "INCOMPLETE").unlink()
    final = runs / name
    stage.rename(final)
    temporary = output / (".CURRENT-" + uuid.uuid4().hex)
    try:
        _write(temporary, name, lines=False)
        os.replace(temporary, output / "CURRENT")
    finally:
        temporary.unlink(missing_ok=True)
    # CURRENT is the commit point. Complete unpointed runs are safe orphans.
    return final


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
