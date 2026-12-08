"""Host checks for the combined-project glue. Docker behaviour is in verify.py."""

import json
from pathlib import Path

import pytest

FIXTURES = Path(__file__).resolve().parents[2] / "fixtures"
POLICY = json.loads((FIXTURES / "export-policy.json").read_text())
TICKETS = {row["id"]: row for row in json.loads((FIXTURES / "tickets.json").read_text())}
CORE = ("id", "title", "status")


def detail(exercise, ident):
    value = TICKETS[ident]
    return exercise.decode_detail(value, {key: value[key] for key in CORE})


@pytest.mark.smoke
def test_fixtures_cover_every_scenario():
    visibilities = {row["visibility"] for row in TICKETS.values()}
    assert {"internal", "restricted"} <= visibilities
    assert visibilities - set(POLICY["visibility_acl"]), "an unmapped visibility is required"


@pytest.mark.exercise
def test_detail_keeps_core_and_text_fields(exercise):
    row = detail(exercise, "T-101")
    assert row["id"] == "T-101" and row["status"] == "open"
    assert row["description"].startswith("The VPN client")
    assert row["visibility"] == "internal"


@pytest.mark.exercise
def test_detail_rejects_non_text_and_omits_absent(exercise):
    core = {"id": "T-9", "title": "t", "status": "open"}
    with pytest.raises(ValueError):
        exercise.decode_detail({**core, "description": 7}, core)
    assert "created" not in exercise.decode_detail(core, core)


@pytest.mark.exercise
def test_source_record_matches_contract_fields(exercise):
    record = exercise.to_source_record(detail(exercise, "T-104"), POLICY)
    assert record == {
        "ticket_id": "T-104", "subject": "Payroll correction approval",
        "description": TICKETS["T-104"]["description"], "created": "2026-12-03T09:00:00Z",
        "updated": "2026-12-03T09:20:00Z", "type": "ticket", "tenant": "alpha",
        "status": "open", "acl": ["finance"],
    }


@pytest.mark.exercise
def test_unmapped_visibility_gets_no_access(exercise):
    record = exercise.to_source_record(detail(exercise, "T-106"), POLICY)
    assert "acl" not in record
    record = exercise.to_source_record({"id": "T-7", "title": "t", "status": "open"}, POLICY)
    assert "acl" not in record and "description" not in record


@pytest.mark.exercise
def test_policy_list_is_copied_not_shared(exercise):
    record = exercise.to_source_record(detail(exercise, "T-101"), POLICY)
    record["acl"].append("everyone")
    assert POLICY["visibility_acl"]["internal"] == ["support"]


@pytest.mark.exercise
def test_corpus_filters_tenant_and_scope_and_flattens(exercise):
    chunks = [
        {"tenant": "alpha", "acl": ["support"], "text": "Line one\nwraps here."},
        {"tenant": "alpha", "acl": ["finance"], "text": "Payroll detail."},
        {"tenant": "beta", "acl": ["support"], "text": "Other tenant."},
        {"tenant": "alpha", "acl": ["support", "oncall"], "text": "Line  one wraps\there."},
        {"tenant": "alpha", "acl": [], "text": "No scope."},
    ]
    assert exercise.derive_corpus(chunks, tenant="alpha", scope="support") == ["Line one wraps here."]
