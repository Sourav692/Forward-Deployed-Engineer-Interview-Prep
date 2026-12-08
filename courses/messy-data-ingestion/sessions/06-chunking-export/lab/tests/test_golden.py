"""Freeze observed reference output alongside independent accounting/property tests."""

import json
from pathlib import Path
import pytest

COURSE = Path(__file__).resolve().parents[4]


def stable(value):
    if isinstance(value, dict):
        return {
            key: stable(item) for key, item in value.items() if key != "ingested_at"
        }
    if isinstance(value, list):
        return [stable(item) for item in value]
    return value


@pytest.mark.exercise
@pytest.mark.parametrize(
    "source,expected,counts",
    [
        ("corpus/inbox", "corpus/expected", (22, 9, 1, 12)),
        ("capstone/fixtures/inbox", "capstone/fixtures/expected", (7, 4, 1, 2)),
    ],
)
def test_public_acceptance_variant_and_golden_outputs(
    exercise, tmp_path, source, expected, counts
):
    result = exercise.run_pipeline(
        COURSE / source, tmp_path, ingested_at="2026-12-10T00:00:00Z"
    )
    assert (
        tuple(
            result["summary"][key]
            for key in ["records_read", "accepted", "duplicate", "quarantined"]
        )
        == counts
    )
    run = Path(result["run"])
    for path in sorted((COURSE / expected).glob("*.json*")):
        actual = run / path.name
        if path.suffix == ".json":
            assert stable(json.loads(actual.read_text())) == json.loads(
                path.read_text()
            )
        else:
            assert [
                stable(json.loads(line)) for line in actual.read_text().splitlines()
            ] == [json.loads(line) for line in path.read_text().splitlines()]
