import inspect
import json
from pathlib import Path

import pytest

INBOX = Path(__file__).resolve().parents[4] / "corpus/inbox"


def kinds(items):
    return [item["kind"] for item in items]


@pytest.mark.smoke
def test_text_reader_and_empty_summary(exercise):
    [item] = list(exercise.read_text(INBOX / "runbook.md"))
    assert item["data"]["title"] == "Restore the ticket export job"
    assert exercise.summarize([])["records_read"] == 0


@pytest.mark.exercise
def test_jsonl_reports_every_nonblank_line(exercise):
    items = list(exercise.read_jsonl(INBOX / "kb.jsonl"))
    assert kinds(items) == [
        "record",
        "blank",
        "error",
        "error",
        "error",
        "record",
        "record",
        "record",
        "record",
    ]
    errors = [
        (i["line"], i["record_number"], i["reason"])
        for i in items
        if i["kind"] == "error"
    ]
    assert errors == [(3, 2, "json_decode"), (4, 3, "not_object"), (5, 4, "encoding")]
    assert all(i["source_file"] == "kb.jsonl" for i in items)
    assert items[1] == {"kind": "blank", "source_file": "kb.jsonl", "line": 2}
    assert all("raw" in i for i in items if i["kind"] == "error")


@pytest.mark.exercise
def test_readers_are_lazy_iterators(exercise, tmp_path):
    path = tmp_path / "late.jsonl"
    path.write_text('{"id": 1}\n{"id": 2}\n{broken\n')
    items = exercise.read_jsonl(path)
    assert inspect.isgenerator(items)
    assert next(items)["data"] == {"id": 1}
    assert inspect.isgenerator(exercise.read_csv(INBOX / "tickets-a.csv"))


@pytest.mark.exercise
def test_csv_multiline_logical_numbers_and_start_lines(exercise):
    items = list(exercise.read_csv(INBOX / "tickets-a.csv"))
    records = [i for i in items if i["kind"] == "record"]
    assert [(r["record_number"], r["line"]) for r in records] == [
        (1, 2),
        (2, 5),
        (3, 6),
        (5, 11),
        (6, 12),
    ]
    assert "\n\nIf the portal" in records[0]["data"]["description"]
    assert records[2]["data"]["tenant"] == "beta"


@pytest.mark.exercise
def test_csv_blank_lines_and_short_rows_are_accounted(exercise):
    items = list(exercise.read_csv(INBOX / "tickets-a.csv"))
    assert {"kind": "blank", "source_file": "tickets-a.csv", "line": 9} in items
    [error] = [i for i in items if i["kind"] == "error"]
    assert (error["record_number"], error["line"], error["reason"]) == (
        4,
        10,
        "field_count",
    )
    assert items[-1]["data"]["ticket_id"] == "T-105"


@pytest.mark.exercise
def test_damaged_quote_stops_the_file_with_known_position(exercise):
    items = list(exercise.read_csv(INBOX / "damaged.csv"))
    assert kinds(items) == ["record", "record", "file_error"]
    assert items[-1]["reason"] == "csv_boundary_lost"
    assert (items[-1]["line"], items[-1]["records_before"]) == (4, 2)
    assert all("T-203" not in json.dumps(i) for i in items[:2])


@pytest.mark.exercise
def test_undecodable_csv_is_a_file_error_before_any_record(exercise):
    [item] = list(exercise.read_csv(INBOX / "legacy.csv"))
    assert item["kind"] == "file_error" and item["reason"] == "decode_error"
    assert item["records_before"] == 0 and item["byte_offset"] > 0


@pytest.mark.exercise
def test_bom_and_bad_headers(exercise, tmp_path):
    bom = tmp_path / "bom.csv"
    bom.write_bytes("﻿ticket_id,subject\nT-1,Fictional\n".encode())
    [item] = list(exercise.read_csv(bom))
    assert item["data"] == {"ticket_id": "T-1", "subject": "Fictional"}
    duplicate = tmp_path / "dup.csv"
    duplicate.write_text("id,id\n1,2\n")
    [item] = list(exercise.read_csv(duplicate))
    assert (item["kind"], item["reason"]) == ("file_error", "bad_header")


@pytest.mark.exercise
def test_directory_reports_unsupported_files_and_reconciles(exercise):
    items = list(exercise.read_directory(INBOX))
    assert {
        "kind": "file_error",
        "source_file": "scan.pdf",
        "reason": "unsupported_format",
        "line": None,
        "records_before": 0,
    } in items
    assert exercise.summarize(items) == {
        "files": 8,
        "records": 18,
        "record_errors": 4,
        "blank_lines": 2,
        "file_errors": 3,
        "records_read": 22,
    }


@pytest.mark.exercise
def test_quarantine_file_keeps_reason_and_location(exercise, tmp_path):
    items = list(exercise.read_directory(INBOX))
    out = tmp_path / "quarantine.jsonl"
    assert exercise.write_quarantine(items, out) == 7
    rows = [json.loads(line) for line in out.read_text().splitlines()]
    assert all(row["reason"] and row["source_file"] for row in rows)
    assert {row["reason"] for row in rows} == {
        "json_decode",
        "not_object",
        "encoding",
        "field_count",
        "csv_boundary_lost",
        "decode_error",
        "unsupported_format",
    }


@pytest.mark.exercise
def test_empty_files_are_visible_without_inventing_records(exercise, tmp_path):
    (tmp_path / "empty.csv").write_text("id,title\n")
    (tmp_path / "empty.jsonl").write_bytes(b"")
    items = list(exercise.read_directory(tmp_path))
    assert len([row for row in items if row["kind"] == "file"]) == 2
    summary = exercise.summarize(items)
    assert (
        summary["files"] == 2 and summary["records_read"] == summary["file_errors"] == 0
    )


@pytest.mark.exercise
def test_read_error_after_a_known_record_preserves_prior_evidence(
    exercise, tmp_path, monkeypatch
):
    path = tmp_path / "late.jsonl"
    path.write_text("fictional fixture")

    def fail_after_record(path):
        yield {
            "kind": "record",
            "source_file": path.name,
            "record_number": 1,
            "line": 1,
            "data": {"id": "one"},
        }
        raise OSError("Injected file read failure")

    monkeypatch.setitem(exercise.READERS, ".jsonl", fail_after_record)
    items = list(exercise.read_directory(tmp_path))
    assert items[-1]["kind"] == "file_error" and items[-1]["reason"] == "read_error"
    assert items[-1]["records_before"] == 1


@pytest.mark.exercise
def test_utf8_error_offset_at_decoder_chunk_boundary(exercise, tmp_path):
    path = tmp_path / "boundary.csv"
    path.write_bytes(b"a" * 65535 + b"\xe2\x82\xff")
    assert exercise.check_utf8(path) == 65535
    path.write_bytes(b"a" * 65535 + b"\xe2\x82")
    assert exercise.check_utf8(path) == 65535
