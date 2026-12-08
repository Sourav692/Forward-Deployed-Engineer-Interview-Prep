from copy import deepcopy
import json
from pathlib import Path

import pytest

CONTRACT = json.loads(
    (Path(__file__).resolve().parents[4] / "corpus/contract.json").read_text()
)
HELPDESK, KB, RUNBOOKS = (
    CONTRACT["sources"][name] for name in ("helpdesk", "kb", "runbooks")
)


def item(data, source_file="kb.jsonl", number=1):
    return {
        "kind": "record",
        "source_file": source_file,
        "record_number": number,
        "line": number,
        "data": data,
    }


def kb(**changes):
    data = {
        "id": "KB-1",
        "title": "Reset a password",
        "body": "Open the support portal and choose Reset password.",
        "created": "2026-11-20T08:00:00Z",
        "updated": "2026-11-28T08:00:00Z",
        "kind": "article",
        "tenant": "alpha",
        "acl": ["support", "employees"],
    }
    data.update(changes)
    return {key: value for key, value in data.items() if value is not ...}


def codes(result):
    return [(issue["code"], issue["field"]) for issue in result["issues"]]


@pytest.mark.smoke
def test_empty_text_and_clean_record(exercise):
    assert exercise.normalize_text(None) == ""
    result = exercise.canonicalize(item(kb()), KB)
    assert result["issues"] == [] and result["record"]["source_record_id"] == "KB-1"


@pytest.mark.exercise
def test_text_keeps_structure_and_uses_real_newlines(exercise):
    raw = "# Steps\r\n\r\nFirst line.   \r\n    indented command\r\n\r\n\r\n\r\nLast, with punctuation!\r\n"
    assert (
        exercise.normalize_text(raw)
        == "# Steps\n\nFirst line.\n    indented command\n\nLast, with punctuation!"
    )
    assert "\\n" not in exercise.normalize_text("a\r\nb")
    assert exercise.normalize_text("Café") == "Café"
    once = exercise.normalize_text(raw)
    assert exercise.normalize_text(once) == once


@pytest.mark.exercise
@pytest.mark.parametrize(
    "value, zone, expected",
    [
        ("2026-12-01T09:00:00+05:30", None, "2026-12-01T03:30:00Z"),
        ("2026-12-01T09:00:00Z", None, "2026-12-01T09:00:00Z"),
        ("2026-12-01 10:15", "Asia/Kolkata", "2026-12-01T04:45:00Z"),
        ("2026-07-01T09:00:00", "Europe/Berlin", "2026-07-01T07:00:00Z"),
        ("  ", None, None),
    ],
)
def test_timestamps_convert_to_utc(exercise, value, zone, expected):
    assert exercise.parse_timestamp(value, zone=zone) == expected


@pytest.mark.exercise
@pytest.mark.parametrize(
    "value, zone, code",
    [
        ("2026-12-01 10:15", None, "ambiguous_timezone"),
        ("03/04/2026 10:00", "Asia/Kolkata", "ambiguous_date_format"),
        ("2026-10-25T02:30:00", "Europe/Berlin", "ambiguous_local_time"),
        ("2026-03-29T02:30:00", "Europe/Berlin", "nonexistent_local_time"),
        ("next Tuesday", None, "invalid_timestamp"),
    ],
)
def test_timestamps_refuse_to_guess(exercise, value, zone, code):
    with pytest.raises(exercise.TimestampError) as caught:
        exercise.parse_timestamp(value, zone=zone)
    assert caught.value.code == code


@pytest.mark.exercise
def test_declared_format_resolves_slash_dates(exercise):
    assert (
        exercise.parse_timestamp(
            "03/04/2026 10:00", zone="UTC", formats=["%d/%m/%Y %H:%M"]
        )
        == "2026-04-03T10:00:00Z"
    )


@pytest.mark.exercise
def test_renamed_column_is_schema_drift_not_a_guess(exercise):
    data = kb(body=...)
    data["body_text"] = (
        "Every laptop must use full-disk encryption before it joins the network."
    )
    result = exercise.canonicalize(item(data), KB)
    assert result["record"] is None
    assert codes(result) == [
        ("unknown_field", "body_text"),
        ("missing_required", "text"),
    ]


@pytest.mark.exercise
def test_changed_acl_type_is_reported(exercise):
    result = exercise.canonicalize(item(kb(acl="employees")), KB)
    assert result["record"] is None and ("type_changed", "acl") in codes(result)
    result = exercise.canonicalize(item(kb(tenant=7)), KB)
    assert ("type_changed", "tenant") in codes(result)


@pytest.mark.exercise
def test_aliases_conflicts_and_ignored_fields(exercise):
    same = exercise.canonicalize(
        item(kb(description="Open the support portal and choose Reset password.")), KB
    )
    assert same["issues"] == []
    conflict = exercise.canonicalize(
        item(kb(description="Use the guest network and ask reception.")), KB
    )
    assert codes(conflict) == [("alias_conflict", "text")]
    row = {
        "ticket_id": "T-1",
        "subject": "Fictional",
        "description": "A long enough fictional ticket description.",
        "opened": "",
        "modified": "2026-12-01T09:00:00Z",
        "type": "ticket",
        "tenant": "alpha",
        "acl": "support; audit;support",
        "internal_priority": "p1",
    }
    result = exercise.canonicalize(item(row, "tickets-a.csv", 4), HELPDESK)
    assert result["issues"] == []
    record = result["record"]
    assert record["acl"] == ["audit", "support"] and record["created_at"] is None
    assert record["source_uri"] == "tickets-a.csv#record=4"
    assert "internal_priority" not in record


@pytest.mark.exercise
def test_originals_retained_and_input_unchanged(exercise):
    data = kb(updated="2026-11-28T13:30:00+05:30", title="  Café hours ")
    before = deepcopy(data)
    record = exercise.canonicalize(item(data), KB)["record"]
    assert data == before
    assert record["updated_at"] == "2026-11-28T08:00:00Z"
    assert record["source_timestamps"]["updated_at"] == "2026-11-28T13:30:00+05:30"
    assert record["title"] == "Café hours"


@pytest.mark.exercise
def test_minimum_content_defaults_and_missing_scope(exercise):
    assert codes(exercise.canonicalize(item(kb(body="See above.")), KB)) == [
        ("text_too_short", "text")
    ]
    assert codes(exercise.canonicalize(item(kb(acl=...)), KB)) == [
        ("missing_required", "acl")
    ]
    runbook = exercise.canonicalize(
        item(
            {"title": "Fictional", "text": "A fictional runbook with enough words."},
            "runbook.md",
        ),
        RUNBOOKS,
    )["record"]
    assert (runbook["tenant"], runbook["acl"], runbook["record_type"]) == (
        "alpha",
        ["oncall", "support"],
        "runbook",
    )


@pytest.mark.exercise
def test_timestamp_problems_become_issues(exercise):
    result = exercise.canonicalize(item(kb(updated="2026-11-01 09:00")), KB)
    assert codes(result) == [("ambiguous_timezone", "updated_at")]
