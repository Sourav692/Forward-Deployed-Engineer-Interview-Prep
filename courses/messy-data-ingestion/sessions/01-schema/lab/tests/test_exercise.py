from copy import deepcopy
import json
from pathlib import Path
import pytest

COURSE = Path(__file__).resolve().parents[4]
CONTRACT = json.loads((COURSE / "corpus/contract.json").read_text())


@pytest.mark.smoke
def test_empty_contract_is_reviewable(exercise):
    assert isinstance(exercise.review_contract({}), list)


@pytest.mark.exercise
def test_complete_dictionary_retains_source_fields_and_declared_additions(exercise):
    fields = exercise.data_dictionary()
    assert set(fields) == {
        "doc_id",
        "source_system",
        "source_record_id",
        "title",
        "text",
        "created_at",
        "updated_at",
        "record_type",
        "acl",
        "source_uri",
        "content_hash",
        "ingested_at",
        "tenant",
        "revision_id",
    }
    assert all(isinstance(value, str) and len(value) > 10 for value in fields.values())


@pytest.mark.exercise
def test_profile_exposes_types_errors_and_multiline_records(exercise):
    report = exercise.profile(COURSE / "corpus/inbox")
    assert len(report) == 8
    assert report["tickets-a.csv"]["counts"] == {"record": 5, "blank": 1, "error": 1}
    assert report["kb.jsonl"]["fields"]["acl"] == ["list"]
    assert report["kb.jsonl"]["missing"]["id"] == 1
    assert report["kb.jsonl"]["missing"]["acl"] == 1
    assert report["kb-v2.jsonl"]["fields"]["acl"] == ["list", "str"]
    assert report["legacy.csv"]["counts"] == {"file_error": 1}
    assert report["scan.pdf"]["counts"] == {"file_error": 1}


@pytest.mark.exercise
def test_known_contract_has_explicit_decisions(exercise):
    before = deepcopy(CONTRACT)
    assert exercise.review_contract(CONTRACT) == []
    assert CONTRACT == before


@pytest.mark.exercise
@pytest.mark.parametrize(
    "change", ["scope", "default_acl", "aliases", "unknown", "missing_id", "source"]
)
def test_contract_review_does_not_invent_policy(exercise, change):
    contract = deepcopy(CONTRACT)
    kb = contract["sources"]["kb"]
    if change == "scope":
        del kb["fields"]["tenant"]
    elif change == "default_acl":
        kb["defaults"]["acl"] = []
    elif change == "aliases":
        kb["fields"]["title"].append("body")
    elif change == "unknown":
        del kb["unknown_fields"]
    elif change == "missing_id":
        del kb["missing_id"]
    else:
        contract["files"]["new.jsonl"] = "undeclared-source"
    assert exercise.review_contract(contract)


@pytest.mark.exercise
def test_empty_file_profile_preserves_file_inventory(exercise, tmp_path):
    (tmp_path / "empty.csv").write_text("id,title\n")
    report = exercise.profile(tmp_path)
    assert set(report) == {"empty.csv"} and report["empty.csv"]["counts"] == {}
