from copy import deepcopy
import json
from pathlib import Path
import subprocess
import sys

import pytest


def records():
    return json.loads((Path(__file__).resolve().parents[1] / "fixtures/documents.json").read_text())


@pytest.mark.smoke
def test_import_and_empty_batch(exercise):
    assert exercise.deduplicate([])["summary"]["read"] == 0


@pytest.mark.exercise
def test_fixture_outcomes_and_lineage(exercise):
    source = records()
    source[1]["record_type"] = "ticket"
    source[1]["export_batch"] = "fictional-batch-b"
    before = deepcopy(source)
    result = exercise.deduplicate(source)
    assert result["summary"] == {"read": 9, "accepted": 7, "duplicate": 2}
    assert source == before
    canonical = {doc["revision_id"]: doc for doc in result["documents"]}
    for duplicate in result["duplicates"]:
        assert duplicate["canonical_revision_id"] in canonical
        assert duplicate["canonical_source_uri"] == canonical[duplicate["canonical_revision_id"]]["source_uri"]
        assert duplicate["source_uri"] in {row["source_uri"] for row in source}
        assert duplicate["input_metadata"]["updated_at"] == source[duplicate["input_index"]]["updated_at"]
        assert duplicate["input_metadata"] == {key: value for key, value in source[duplicate["input_index"]].items() if key != "text"}


@pytest.mark.exercise
def test_tenant_acl_source_and_business_id_are_boundaries(exercise):
    source = records()[0]
    ids = [exercise.identity(source)[0]]
    for changes in ({"tenant": "other"}, {"acl": ["administrators"]}, {"source_system": "other"}, {"source_record_id": "other"}):
        row = {**source, **changes}
        ids.append(exercise.identity(row)[0])
        assert len(exercise.deduplicate([source, row])["documents"]) == 2
    assert len(set(ids)) == 5


@pytest.mark.exercise
def test_revisions_retained_and_cosmetic_metadata_does_not_change_identity(exercise):
    source = records()[0]
    changed = {**source, "text": "A changed instruction."}
    old, new = exercise.identity(source), exercise.identity(changed)
    assert old[0] == new[0] and old[1] != new[1]
    assert exercise.identity({**source, "updated_at": "2026-12-03T10:00:00Z"}) == old
    assert len(exercise.deduplicate([source, changed])["documents"]) == 2
    assert exercise.identity({**source, "title": "A changed heading"})[1] != old[1]


@pytest.mark.exercise
def test_fallback_is_stable_but_cannot_track_content_updates(exercise):
    source = records()[6]
    assert exercise.identity(source) == exercise.identity(deepcopy(source))
    assert exercise.identity(source)[0] != exercise.identity({**source, "text": "Changed note."})[0]


@pytest.mark.exercise
def test_unicode_and_actual_newlines(exercise):
    source = {**records()[0], "text": "cafe\u0301\r\n  code"}
    other = {**source, "text": "caf\u00e9\n  code"}
    assert exercise.identity(source) == exercise.identity(other)
    assert exercise.normalize_text(source["text"]) == "caf\u00e9\n  code"


@pytest.mark.exercise
def test_acl_order_equivalence_and_missing_scope_rejection(exercise):
    source = {**records()[0], "acl": ["support", "audit", "support"]}
    assert exercise.identity(source) == exercise.identity({**source, "acl": ["audit", "support"]})


@pytest.mark.exercise
@pytest.mark.parametrize("changes", [{"tenant": None}, {"acl": None}, {"acl": []}, {"acl": [""]}, {"source_record_id": 3}, {"source_uri": None}])
def test_invalid_contract_fails_batch(exercise, changes):
    with pytest.raises(exercise.ContractError):
        exercise.deduplicate([records()[0], {**records()[1], **changes}])


@pytest.mark.exercise
def test_candidates_never_merge_access_scopes(exercise):
    result = exercise.deduplicate(records())
    docs = {doc["revision_id"]: doc for doc in result["documents"]}
    assert {c["reason"] for c in result["review_candidates"]} == {"content_match", "near_duplicate"}
    for candidate in result["review_candidates"]:
        a, b = docs[candidate["left_revision_id"]], docs[candidate["right_revision_id"]]
        assert (a["tenant"], a["acl"], a["source_system"]) == (b["tenant"], b["acl"], b["source_system"])
        assert a["doc_id"] != b["doc_id"]


@pytest.mark.exercise
def test_rerun_and_reordering_preserve_document_ids(exercise):
    first = exercise.deduplicate(records())
    assert first == exercise.deduplicate(records())
    reverse = exercise.deduplicate(list(reversed(records())))
    assert [doc["revision_id"] for doc in first["documents"]] == [doc["revision_id"] for doc in reverse["documents"]]


@pytest.mark.exercise
def test_ids_survive_a_new_python_process(exercise):
    script = "from pathlib import Path; import importlib.util,json; p=Path(" + repr(str(exercise.__file__)) + "); s=importlib.util.spec_from_file_location('selected',p); m=importlib.util.module_from_spec(s); s.loader.exec_module(m); print(json.dumps(m.identity(json.loads(" + repr(json.dumps(records()[0])) + "))))"
    output = subprocess.run([sys.executable, "-c", script], check=True, capture_output=True, text=True).stdout
    assert tuple(json.loads(output)) == exercise.identity(records()[0])
