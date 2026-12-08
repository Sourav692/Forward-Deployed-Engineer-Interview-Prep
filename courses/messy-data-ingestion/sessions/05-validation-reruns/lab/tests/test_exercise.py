from copy import deepcopy
import json
from pathlib import Path
import pytest
from crash_course_tools import load_module

COURSE = Path(__file__).resolve().parents[4]
c = load_module(COURSE / "support.py")
CONTRACT = json.loads((COURSE / "corpus/contract.json").read_text())
STAMP = "2026-12-08T00:00:00Z"


def batch(exercise, previous=(), stamp=STAMP):
    return exercise.process(
        c.parse.read_directory(COURSE / "corpus/inbox"),
        CONTRACT,
        previous=previous,
        ingested_at=stamp,
    )


@pytest.mark.smoke
def test_empty_input_is_runnable(exercise):
    assert (
        exercise.process([], CONTRACT, ingested_at=STAMP)["summary"]["records_read"]
        == 0
    )


@pytest.mark.exercise
def test_corpus_has_disjoint_reconciled_outcomes(exercise):
    result = batch(exercise)
    summary = result["summary"]
    assert {
        key: summary[key]
        for key in [
            "records_read",
            "accepted",
            "new",
            "updated",
            "unchanged",
            "duplicate",
            "quarantined",
            "blank_lines",
            "failed_files",
            "files",
        ]
    } == {
        "records_read": 22,
        "accepted": 9,
        "new": 9,
        "updated": 0,
        "unchanged": 0,
        "duplicate": 1,
        "quarantined": 12,
        "blank_lines": 2,
        "failed_files": 3,
        "files": 8,
    }
    assert len(result["outcomes"]) == 22
    assert len({row["source_uri"] for row in result["outcomes"]}) == 22
    assert (
        sum(
            summary[key]
            for key in ["new", "updated", "unchanged", "duplicate", "quarantined"]
        )
        == 22
    )
    assert (
        summary["accepted"]
        == summary["new"] + summary["updated"] + summary["unchanged"]
    )


@pytest.mark.exercise
def test_quarantine_is_located_and_failure_remainders_are_separate(exercise):
    result = batch(exercise)
    assert all(
        row["issues"] and row["source_file"] and row["record_number"] and row["line"]
        for row in result["quarantine"]
    )
    assert all(
        row["pipeline_version"] == "ingest-course-1" and row["ingested_at"] == STAMP
        for row in result["quarantine"]
    )
    assert {row["reason"] for row in result["file_errors"]} == {
        "csv_boundary_lost",
        "decode_error",
        "unsupported_format",
    }
    [damaged] = [
        row for row in result["file_errors"] if row["source_file"] == "damaged.csv"
    ]
    assert damaged["records_before"] == 2
    assert "T-203" not in json.dumps(result["documents"])


@pytest.mark.exercise
def test_rerun_is_unchanged_and_operational_time_does_not_change_identity(exercise):
    first = batch(exercise)
    second = batch(exercise, first["documents"], "2026-12-09T00:00:00Z")
    assert second["summary"]["unchanged"] == 9
    assert second["summary"]["new"] == second["summary"]["updated"] == 0
    keys = lambda result: {
        (row["doc_id"], row["revision_id"], row["content_hash"])
        for row in result["documents"]
    }
    assert keys(first) == keys(second)


@pytest.mark.exercise
def test_changed_known_document_is_updated_not_double_counted(exercise):
    first = batch(exercise)
    item = next(
        row
        for row in c.parse.read_directory(COURSE / "corpus/inbox")
        if row["kind"] == "record" and row["source_file"] == "kb.jsonl"
    )
    item = deepcopy(item)
    item["data"]["body"] = (
        "A changed fictional support procedure with sufficient usable content."
    )
    updated = exercise.process(
        [item], CONTRACT, previous=first["documents"], ingested_at=STAMP
    )
    assert updated["summary"]["updated"] == updated["summary"]["accepted"] == 1
    assert updated["summary"]["new"] == updated["summary"]["unchanged"] == 0


@pytest.mark.exercise
def test_duplicate_lineage_and_scopes_survive(exercise):
    result = batch(exercise)
    [duplicate] = result["duplicates"]
    assert duplicate["source_uri"].startswith("tickets-b.csv")
    assert duplicate["canonical_source_uri"].startswith("tickets-a.csv")
    assert duplicate["input_metadata"]["source_location"]["file"] == "tickets-b.csv"
    ids = {
        row["doc_id"]
        for row in result["documents"]
        if row["source_record_id"] == "T-100"
    }
    assert len(ids) == 2  # alpha revisions and a beta copy retain distinct scopes.


@pytest.mark.exercise
def test_process_preserves_inputs_and_contract(exercise):
    items = list(c.parse.read_directory(COURSE / "corpus/inbox"))
    before, config = deepcopy(items), deepcopy(CONTRACT)
    exercise.process(items, CONTRACT, ingested_at=STAMP)
    assert items == before and CONTRACT == config


@pytest.mark.exercise
def test_publication_commit_and_interrupted_replacement(exercise, tmp_path):
    result = batch(exercise)
    first = exercise.publish(result, tmp_path)
    assert (
        first.is_dir()
        and (first / "COMPLETE").exists()
        and not (first / "INCOMPLETE").exists()
    )
    pointer = (tmp_path / "CURRENT").read_bytes()
    assert len(exercise.read_previous(tmp_path)) == 9
    with pytest.raises(OSError):
        exercise.publish(result, tmp_path, fail_after=2)
    assert (tmp_path / "CURRENT").read_bytes() == pointer
    assert list((tmp_path / "runs").glob(".staging-*/INCOMPLETE"))
    assert len(exercise.read_previous(tmp_path)) == 9


@pytest.mark.exercise
def test_failed_pointer_swap_leaves_previous_snapshot(exercise, tmp_path, monkeypatch):
    result = batch(exercise)
    exercise.publish(result, tmp_path)
    original = (tmp_path / "CURRENT").read_bytes()

    def fail(*args):
        raise OSError("Injected pointer replacement failure")

    monkeypatch.setattr(exercise.os, "replace", fail)
    with pytest.raises(OSError):
        exercise.publish(result, tmp_path)
    assert (tmp_path / "CURRENT").read_bytes() == original
    assert not list(tmp_path.glob(".CURRENT-*"))


@pytest.mark.exercise
def test_corrupt_or_uncommitted_pointer_never_silently_resets(exercise, tmp_path):
    assert exercise.read_previous(tmp_path) == []
    (tmp_path / "CURRENT").write_text('"../../outside"')
    with pytest.raises(ValueError):
        exercise.read_previous(tmp_path)
    (tmp_path / "CURRENT").write_text(json.dumps("run-" + "a" * 32))
    with pytest.raises(ValueError):
        exercise.read_previous(tmp_path)
