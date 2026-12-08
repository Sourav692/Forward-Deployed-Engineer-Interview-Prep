from copy import deepcopy
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import pytest
from crash_course_tools import load_module

COURSE = Path(__file__).resolve().parents[4]
c = load_module(COURSE / "support.py")
publishing = load_module(
    COURSE / "sessions/05-validation-reruns/lab/solution/exercise.py"
)
CONTRACT = json.loads((COURSE / "corpus/contract.json").read_text())
STAMP = "2026-12-08T00:00:00Z"


def document(text=None):
    batch = publishing.process(
        c.parse.read_directory(COURSE / "corpus/inbox"), CONTRACT, ingested_at=STAMP
    )
    doc = deepcopy(
        next(row for row in batch["documents"] if row["source_system"] == "runbooks")
    )
    if text is not None:
        doc["text"] = text
        doc["doc_id"], doc["revision_id"], doc["content_hash"] = c.identity.identity(
            doc
        )
    return doc


def read_rows(run, name):
    return [
        json.loads(line)
        for line in (Path(run) / (name + ".jsonl")).read_text().splitlines()
    ]


@pytest.mark.smoke
def test_small_document_is_runnable(exercise):
    assert (
        exercise.chunk_document(document("Small fictional document."))[0]["text"]
        == "Small fictional document."
    )


@pytest.mark.exercise
@pytest.mark.parametrize("size,overlap", [(90, 0), (90, 20), (180, 30), (12, 11)])
def test_chunk_bounds_overlap_and_character_coverage(exercise, size, overlap):
    doc = document()
    rows = exercise.chunk_document(doc, size=size, overlap=overlap)
    covered = set()
    for index, row in enumerate(rows):
        assert row["chunk_index"] == index
        assert 0 < len(row["text"]) <= size
        assert row["text"] == doc["text"][row["start"] : row["end"]]
        covered.update(range(row["start"], row["end"]))
        if index:
            assert row["start"] == rows[index - 1]["end"] - overlap
            assert row["start"] > rows[index - 1]["start"]
    assert covered == set(range(len(doc["text"])))


@pytest.mark.exercise
def test_paragraph_boundary_is_preferred_before_hard_cut(exercise):
    doc = document(
        "# First\n\n"
        + "Alpha procedure. " * 3
        + "\n\n# Second\n\n"
        + "Beta procedure. " * 5
    )
    rows = exercise.chunk_document(doc, size=90, overlap=0)
    assert rows[0]["text"].endswith("\n\n")
    assert "# Second" not in rows[0]["text"]
    assert rows[1]["text"].startswith("# Second")


@pytest.mark.exercise
def test_long_unbroken_content_still_makes_progress(exercise):
    rows = exercise.chunk_document(document("x" * 500), size=73, overlap=13)
    assert all(0 < len(row["text"]) <= 73 for row in rows)
    assert rows[-1]["end"] == 500


@pytest.mark.exercise
def test_metadata_and_distinct_chunk_fingerprint_survive(exercise):
    doc = document()
    before = deepcopy(doc)
    rows = exercise.chunk_document(doc, size=90, overlap=20)
    for row in rows:
        for key in [
            "doc_id",
            "revision_id",
            "title",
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
            "source_location",
        ]:
            assert row[key] == doc[key]
        assert (
            row["chunk_content_hash"]
            == hashlib.sha256(row["text"].encode()).hexdigest()
        )
    assert doc == before
    rows[0]["acl"].append("changed-in-scratch")
    assert doc == before


@pytest.mark.exercise
def test_chunk_identity_depends_on_revision_and_policy_not_ingestion_time(exercise):
    doc = document()
    doc["source_record_id"] = "durable-chunk-fixture"
    doc["doc_id"], doc["revision_id"], doc["content_hash"] = c.identity.identity(doc)
    ids = lambda value, **options: [
        row["chunk_id"] for row in exercise.chunk_document(value, **options)
    ]
    first = ids(doc)
    later = deepcopy(doc)
    later["ingested_at"] = "2026-12-09T00:00:00Z"
    assert ids(later) == first
    assert ids(doc, size=170) != first
    assert ids(doc, policy="chars-v2") != first
    changed = deepcopy(doc)
    changed["text"] += "\n\nA newly added source revision."
    changed["doc_id"], changed["revision_id"], changed["content_hash"] = (
        c.identity.identity(changed)
    )
    assert changed["doc_id"] == doc["doc_id"]
    assert changed["revision_id"] != doc["revision_id"]
    assert set(ids(changed)).isdisjoint(first)


@pytest.mark.exercise
@pytest.mark.parametrize(
    "changes", [{"acl": None}, {"acl": []}, {"tenant": ""}, {"revision_id": "tampered"}]
)
def test_unknown_scope_or_inconsistent_identity_is_rejected(exercise, changes):
    doc = document()
    doc.update(changes)
    with pytest.raises(ValueError):
        exercise.chunk_document(doc)


@pytest.mark.exercise
@pytest.mark.parametrize(
    "size,overlap", [(0, 0), (10, -1), (10, 10), (True, 0), (10, 1.5)]
)
def test_chunk_policy_configuration(exercise, size, overlap):
    with pytest.raises(ValueError):
        exercise.chunk_document(document(), size=size, overlap=overlap)


@pytest.mark.exercise
def test_full_pipeline_publication_exit_status_and_rerun(exercise, tmp_path):
    before = c.hashes(COURSE / "corpus/inbox")
    first = exercise.run_pipeline(COURSE / "corpus/inbox", tmp_path, ingested_at=STAMP)
    assert first["exit_code"] == 3
    assert first["summary"]["records_read"] == 22 and first["summary"]["accepted"] == 9
    assert len(read_rows(first["run"], "chunks")) == first["summary"]["chunks"]
    second = exercise.run_pipeline(
        COURSE / "corpus/inbox", tmp_path, ingested_at="2026-12-09T00:00:00Z"
    )
    assert second["summary"]["unchanged"] == 9
    ids = lambda report: [row["chunk_id"] for row in read_rows(report["run"], "chunks")]
    assert ids(first) == ids(second) and c.hashes(COURSE / "corpus/inbox") == before


@pytest.mark.exercise
def test_interrupted_export_cannot_advance_current(exercise, tmp_path):
    exercise.run_pipeline(COURSE / "corpus/inbox", tmp_path, ingested_at=STAMP)
    before = (tmp_path / "CURRENT").read_bytes()
    with pytest.raises(OSError):
        exercise.run_pipeline(COURSE / "corpus/inbox", tmp_path, fail_after=2)
    assert (tmp_path / "CURRENT").read_bytes() == before


@pytest.mark.exercise
def test_changed_input_during_read_rejects_publication(exercise, tmp_path, monkeypatch):
    original = c.hashes
    calls = 0

    def drift(path):
        nonlocal calls
        calls += 1
        result = original(path)
        if calls > 1:
            result["changed-during-read"] = "different"
        return result

    monkeypatch.setattr(c, "hashes", drift)
    with pytest.raises(RuntimeError):
        exercise.run_pipeline(COURSE / "corpus/inbox", tmp_path)
    assert not (tmp_path / "CURRENT").exists()


@pytest.mark.exercise
def test_changed_schema_requires_explicit_mapping_and_encoding(exercise, tmp_path):
    inbox = tmp_path / "inbox"
    inbox.mkdir()
    (inbox / "kb-v2.jsonl").write_bytes(
        (COURSE / "corpus/inbox/kb-v2.jsonl").read_bytes()
    )
    first = exercise.run_pipeline(inbox, tmp_path / "old")
    assert first["summary"]["quarantined"] == 2
    changed = deepcopy(CONTRACT)
    changed["sources"]["kb-v2"] = deepcopy(changed["sources"]["kb"])
    changed["sources"]["kb-v2"]["fields"]["text"] = ["body", "body_text"]
    # Accepting two explicitly documented encodings requires a contract/normalizer change,
    # rather than silently treating every string ACL as a list. Fix the source fixture's
    # export to a declared separated encoding for this versioned adapter.
    changed["sources"]["kb-v2"]["acl_format"] = "separated"
    changed["sources"]["kb-v2"]["acl_separator"] = ";"
    changed["files"]["kb-v2.jsonl"] = "kb-v2"
    path = tmp_path / "contract.json"
    path.write_text(json.dumps(changed))
    second = exercise.run_pipeline(inbox, tmp_path / "new", contract_path=path)
    assert second["summary"]["accepted"] == 2 and second["summary"]["quarantined"] == 0


@pytest.mark.exercise
def test_output_cannot_pollute_source_directory(exercise, tmp_path):
    inbox = tmp_path / "source"
    inbox.mkdir()
    (inbox / "kb.jsonl").write_bytes((COURSE / "corpus/inbox/kb.jsonl").read_bytes())
    with pytest.raises(ValueError):
        exercise.run_pipeline(inbox, inbox / "output")


@pytest.mark.exercise
def test_selected_cli_wrapper_and_usage_exit_codes(exercise, tmp_path):
    lab = Path(exercise.__file__).resolve().parents[1]
    variant = Path(exercise.__file__).parent.name
    result = subprocess.run(
        [
            sys.executable,
            str(lab / "run.py"),
            "--variant",
            variant,
            str(COURSE / "corpus/inbox"),
            str(tmp_path / "output"),
        ],
        capture_output=True,
        text=True,
    )
    assert result.returncode == 3, result.stderr
    report = json.loads(result.stdout)
    assert report["summary"]["records_read"] == 22 and report["summary"]["chunks"] == 15
    invalid = subprocess.run(
        [sys.executable, str(lab / "run.py"), "--variant", variant, "--unknown"],
        capture_output=True,
        text=True,
    )
    assert invalid.returncode == 2


@pytest.mark.exercise
def test_clean_new_export_returns_zero_and_missing_input_returns_one(
    exercise, tmp_path, capsys
):
    inbox = tmp_path / "inbox"
    inbox.mkdir()
    row = {
        "id": "new-42",
        "title": "Unfamiliar export",
        "body": "A different fictional procedure with enough detail for this validation policy.",
        "updated": "2026-12-01T00:00:00Z",
        "tenant": "gamma",
        "acl": ["readers"],
    }
    (inbox / "kb.jsonl").write_text(json.dumps(row) + "\n")
    result = exercise.run_pipeline(inbox, tmp_path / "clean", size=85, overlap=10)
    assert result["exit_code"] == 0 and result["summary"]["accepted"] == 1
    assert exercise.main([str(tmp_path / "missing"), str(tmp_path / "none")]) == 1
    assert "Run failed" in capsys.readouterr().err
