"""Check a recorded mock against the provisional course gate.

This checks the record's consistency. A reviewer supplies the observations and
scores. It cannot establish authorship, independence, or interview readiness.
"""

import argparse
import json
import math
from pathlib import Path

DIMENSIONS = {"mechanism": 25, "implementation": 30, "debugging": 25, "tradeoffs": 20}
CRITICAL = {
    "docker": {"secrets", "state_preservation", "safe_cleanup", "runtime_boundaries"},
    "integrations": {"write_replay", "redaction", "bounded_calls", "checkpoint_visibility"},
    "ingestion": {"access_scope", "no_silent_loss", "publication", "identity_metadata"},
}
ARTEFACTS = {"baseline", "repair", "regression", "diagram", "decision", "walkthrough"}


def evaluate(record):
    """Return a status without filling missing evidence or awarding points."""
    if not isinstance(record, dict) or type(record.get("schema_version")) is not int or record["schema_version"] != 1:
        raise ValueError("Expected a version-one scorecard object")
    course = record.get("course")
    if course not in CRITICAL or record.get("variant") not in {"a", "b"}:
        raise ValueError("Select a known course and variant a or b")
    if record.get("attempt_kind") not in {"study", "independent"}:
        raise ValueError("attempt_kind must be study or independent")
    for flag in ["independence_confirmed", "prior_exposure"]:
        if record.get(flag) is not None and type(record[flag]) is not bool:
            raise ValueError(flag + " must be true, false, or null")
    if not isinstance(record.get("assistance"), list) or not all(
        isinstance(item, str) and item.strip() for item in record["assistance"]
    ):
        raise ValueError("assistance must be a list of descriptions")
    minutes = record.get("elapsed_minutes")
    if minutes is not None and (
        type(minutes) not in {int, float} or not math.isfinite(minutes) or minutes <= 0
    ):
        raise ValueError("elapsed_minutes must be positive and finite, or null")
    dimensions = record.get("dimensions")
    critical = record.get("critical_checks")
    artefacts = record.get("artefacts")
    if not isinstance(dimensions, dict) or set(dimensions) != set(DIMENSIONS):
        raise ValueError("All four fixed scoring dimensions are required")
    if not isinstance(critical, dict) or set(critical) != CRITICAL[course]:
        raise ValueError("All course critical checks are required, without substitutions")
    if not isinstance(artefacts, dict) or set(artefacts) != ARTEFACTS:
        raise ValueError("All six evidence artefacts are required")
    missing, failures = [], []
    total = 0
    for name, maximum in DIMENSIONS.items():
        entry = dimensions[name]
        if not isinstance(entry, dict):
            raise ValueError("Each dimension requires points and evidence")
        points, evidence = entry.get("points"), entry.get("evidence")
        if not isinstance(evidence, str):
            raise ValueError("Dimension evidence must be text")
        if points is None:
            missing.append(name + " score")
        elif type(points) is not int or not 0 <= points <= maximum:
            raise ValueError(name + " points must be an integer in range")
        else:
            total += points
            if points * 5 < maximum * 3:
                failures.append(name + " below 60%")
        if not evidence.strip():
            missing.append(name + " evidence")
    for name, entry in critical.items():
        if not isinstance(entry, dict) or entry.get("status") not in {
            "pass", "fail", "not_assessed"
        } or not isinstance(entry.get("evidence"), str):
            raise ValueError("Critical checks require status and text evidence")
        if entry["status"] == "not_assessed" or not entry["evidence"].strip():
            missing.append(name + " critical evidence")
        if entry["status"] == "fail":
            failures.append(name + " critical failure")
    for name, evidence in artefacts.items():
        if not isinstance(evidence, str):
            raise ValueError("Artefact references must be text")
        if not evidence.strip():
            missing.append(name + " artefact")
    all_scored = all(dimensions[name].get("points") is not None for name in DIMENSIONS)
    if all_scored and total < 75:
        failures.append("total below 75")
    if failures:
        status = "reassess"
    elif missing:
        status = "incomplete"
    elif record["attempt_kind"] == "study" or record.get("prior_exposure") is True or record["assistance"]:
        status = "practice_only"
    elif record.get("independence_confirmed") is not True or record.get("prior_exposure") is not False or minutes is None:
        status = "incomplete"
        missing.append("observed independence, exposure, and elapsed-time declaration")
    elif minutes > 60:
        status = "reassess"
        failures.append("timed attempt exceeded 60 minutes")
    else:
        status = "meets_provisional_gate"
    return {
        "status": status,
        "total": total if all_scored else None,
        "missing": missing,
        "failures": failures,
        "limit": "Reviewer-recorded evidence only. Thresholds await learner calibration.",
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("scorecard", type=Path)
    args = parser.parse_args()
    try:
        result = evaluate(json.loads(args.scorecard.read_text(encoding="utf-8")))
    except (OSError, ValueError, TypeError) as error:
        parser.error(str(error))
    print(json.dumps(result, indent=2))
    return 0 if result["status"] == "meets_provisional_gate" else 1


if __name__ == "__main__":
    raise SystemExit(main())
