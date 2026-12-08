import json
from pathlib import Path

import pytest


@pytest.mark.smoke
def test_selected_variant_imports(exercise):
    assert callable(exercise.classify)


@pytest.mark.exercise
@pytest.mark.parametrize("record,accepted", [
    ({"text": "Useful ticket"}, True),
    ({"text": "\n\t"}, False),
    ({"text": 42}, False),
    ({}, False),
    (None, False),
    ([], False),
])
def test_record_contract(exercise, record, accepted):
    original = repr(record)
    outcome, reason = exercise.classify(record)
    assert outcome == ("accepted" if accepted else "quarantined")
    if accepted:
        assert reason is None
    else:
        assert isinstance(reason, str) and bool(reason)
    assert repr(record) == original


@pytest.mark.exercise
def test_fixture_counts_reconcile(exercise):
    path = Path(__file__).resolve().parents[1] / "fixtures/records.json"
    records = json.loads(path.read_text())
    outcomes = [exercise.classify(record)[0] for record in records]
    assert outcomes.count("accepted") == 2
    assert outcomes.count("quarantined") == 3
    assert len(records) == outcomes.count("accepted") + outcomes.count("quarantined")
