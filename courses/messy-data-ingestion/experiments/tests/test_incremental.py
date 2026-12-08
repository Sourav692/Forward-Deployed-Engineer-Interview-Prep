from copy import deepcopy
from pathlib import Path
import pytest
from crash_course_tools import load_module

COURSE = Path(__file__).resolve().parents[2]
extension = load_module(COURSE / "experiments/incremental.py")
probe = load_module(COURSE / "interview/code-review/probe.py")


def test_partial_absence_is_not_a_deletion():
    [row, _] = probe.documents()
    scope = ("alpha", ("alpha-readers",), "review-fixture")
    assert extension.revision_manifest([row], [], scope=scope)["delete_revisions"] == []
    assert extension.revision_manifest([row], [], scope=scope, complete_snapshot=True)[
        "delete_revisions"
    ] == [row["revision_id"]]


def test_metadata_change_is_upsert_but_ingestion_time_is_not():
    [row, _] = probe.documents()
    scope = ("alpha", ("alpha-readers",), "review-fixture")
    later = deepcopy(row)
    later["ingested_at"] = "2026-12-09T00:00:00Z"
    assert (
        extension.revision_manifest([row], [later], scope=scope)["upsert_revisions"]
        == []
    )
    later["updated_at"] = "2026-12-02T00:00:00Z"
    assert extension.revision_manifest([row], [later], scope=scope)[
        "upsert_revisions"
    ] == [row["revision_id"]]


def test_scopes_cannot_merge_in_an_incremental_manifest():
    with pytest.raises(ValueError):
        extension.revision_manifest(
            [],
            probe.documents(),
            scope=("alpha", ("alpha-readers",), "review-fixture"),
            complete_snapshot=True,
        )
