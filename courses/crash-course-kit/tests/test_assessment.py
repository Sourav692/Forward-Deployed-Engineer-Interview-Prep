"""Gate boundaries, missing evidence, and critical failures cannot become passes."""

from copy import deepcopy
from pathlib import Path

import pytest
from crash_course_tools import load_module

gate = load_module(Path(__file__).resolve().parents[1] / "assessment/evaluate.py")


def complete(course="docker"):
    return {
        "schema_version": 1, "course": course, "variant": "b",
        "attempt_kind": "independent", "independence_confirmed": True,
        "prior_exposure": False, "assistance": [], "elapsed_minutes": 60,
        "dimensions": {
            name: {"points": maximum, "evidence": "Synthetic test observation"}
            for name, maximum in gate.DIMENSIONS.items()
        },
        "critical_checks": {
            name: {"status": "pass", "evidence": "Synthetic test observation"}
            for name in gate.CRITICAL[course]
        },
        "artefacts": {name: "synthetic-test-only" for name in gate.ARTEFACTS},
    }


@pytest.mark.parametrize("course", sorted(gate.CRITICAL))
def test_complete_record_and_input_preservation(course):
    record = complete(course)
    before = deepcopy(record)
    assert gate.evaluate(record)["status"] == "meets_provisional_gate"
    assert record == before


def test_exact_total_and_dimension_floor():
    record = complete()
    for name, points in zip(gate.DIMENSIONS, [15, 18, 22, 20]):
        record["dimensions"][name]["points"] = points
    assert gate.evaluate(record)["total"] == 75
    assert gate.evaluate(record)["status"] == "meets_provisional_gate"
    record["dimensions"]["mechanism"]["points"] = 14
    assert gate.evaluate(record)["status"] == "reassess"


def test_total_gate_independent_of_dimension_floors():
    record = complete()
    for name, points in zip(gate.DIMENSIONS, [15, 18, 15, 12]):
        record["dimensions"][name]["points"] = points
    assert gate.evaluate(record)["failures"] == ["total below 75"]


@pytest.mark.parametrize("status", ["fail", "not_assessed"])
def test_critical_gate_overrides_high_scores(status):
    record = complete("ingestion")
    record["critical_checks"]["access_scope"]["status"] = status
    assert gate.evaluate(record)["status"] != "meets_provisional_gate"


@pytest.mark.parametrize("mutation", ["exposure", "hint", "study", "unconfirmed", "overtime", "no_evidence"])
def test_evidence_and_independence_required(mutation):
    record = complete()
    if mutation == "exposure": record["prior_exposure"] = True
    if mutation == "hint": record["assistance"] = ["Reviewer supplied the repair"]
    if mutation == "study": record["attempt_kind"] = "study"
    if mutation == "unconfirmed": record["independence_confirmed"] = None
    if mutation == "overtime": record["elapsed_minutes"] = 60.01
    if mutation == "no_evidence": record["artefacts"]["repair"] = ""
    assert gate.evaluate(record)["status"] != "meets_provisional_gate"


@pytest.mark.parametrize("points", [True, -1, 26, 15.5, "25"])
def test_invalid_scores_rejected(points):
    record = complete()
    record["dimensions"]["mechanism"]["points"] = points
    with pytest.raises(ValueError): gate.evaluate(record)


def test_missing_critical_check_cannot_bypass_gate():
    record = complete()
    del record["critical_checks"]["safe_cleanup"]
    with pytest.raises(ValueError): gate.evaluate(record)


@pytest.mark.parametrize("name,floor", [("mechanism", 15), ("implementation", 18), ("debugging", 15), ("tradeoffs", 12)])
def test_each_dimension_floor_blocks_an_otherwise_high_total(name, floor):
    record = complete()
    record["dimensions"][name]["points"] = floor - 1
    result = gate.evaluate(record)
    assert result["total"] >= 75
    assert name + " below 60%" in result["failures"]


def test_claimed_critical_pass_without_observation_is_incomplete():
    record = complete()
    record["critical_checks"]["secrets"]["evidence"] = ""
    assert gate.evaluate(record)["status"] == "incomplete"


@pytest.mark.parametrize("slug", ["docker-for-ai-engineers", "resilient-api-integrations", "messy-data-ingestion"])
def test_published_templates_contain_no_learner_result(slug):
    import json
    courses = Path(__file__).resolve().parents[2]
    record = json.loads((courses / slug / "interview/scorecard-template.json").read_text())
    assert all(entry["points"] is None for entry in record["dimensions"].values())
    assert record["elapsed_minutes"] is None
    assert gate.evaluate(record)["status"] == "incomplete"
