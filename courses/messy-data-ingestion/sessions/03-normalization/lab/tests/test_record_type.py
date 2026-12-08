"""Declared source types are validated rather than inferred from arbitrary labels."""

import json
from pathlib import Path
import pytest

CONTRACT = json.loads(
    (Path(__file__).resolve().parents[4] / "corpus/contract.json").read_text()
)["sources"]["helpdesk"]


@pytest.mark.exercise
@pytest.mark.parametrize(
    "record_type,code", [(None, "missing_required"), ("unexpected", "invalid_value")]
)
def test_missing_or_unknown_helpdesk_type_is_not_accepted(exercise, record_type, code):
    data = {
        "ticket_id": "T-type",
        "subject": "Fictional",
        "description": "A fictional procedure with sufficient body content.",
        "modified": "2026-12-01T00:00:00Z",
        "tenant": "alpha",
        "acl": "support",
        "type": record_type,
    }
    item = {
        "kind": "record",
        "source_file": "tickets-a.csv",
        "record_number": 1,
        "line": 2,
        "data": data,
    }
    result = exercise.canonicalize(item, CONTRACT)
    assert result["record"] is None
    assert {"code": code, "field": "record_type"} in result["issues"]
