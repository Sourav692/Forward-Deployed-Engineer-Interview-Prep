"""Check canonical results and typed failures without network access or retries."""

import argparse
from copy import deepcopy
import json
from pathlib import Path
from crash_course_tools import load_module

HERE = Path(__file__).resolve().parent
c = load_module(HERE.parents[1] / "common.py")


def check(candidate, variant):
    decoder = load_module(candidate).decode_ticket
    wrapper, identifier, title = ("ticket", "ticket_id", "title") if variant == "a" else ("result", "case_id", "subject")
    item = {identifier: "CC08-7", title: "Fictional ticket", "status": "open", "extra": "ignored"}
    payload = {wrapper: item, "request": "safe-correlation"}
    before = deepcopy(payload)
    expected = {"id": "CC08-7", "title": "Fictional ticket", "status": "open"}
    assert decoder(payload, variant=variant) == expected
    assert payload == before, "Decoder changed the raw response"
    same_alias = deepcopy(payload)
    same_alias[wrapper]["id"] = "CC08-7"
    assert decoder(same_alias, variant=variant) == expected
    bad = [None, [], {}, {wrapper: []}]
    for field, value in [(identifier, ""), (identifier, 7), (title, None), (title, ["secret-body-sentinel"]), ("status", "paused"), ("id", "different")]:
        row = deepcopy(payload)
        row[wrapper][field] = value
        bad.append(row)
    missing = deepcopy(payload)
    del missing[wrapper][identifier]
    bad.append(missing)
    for row in bad:
        try:
            decoder(row, variant=variant)
        except c.LegacyBadResponse as error:
            assert "secret-body-sentinel" not in str(error)
        else:
            raise AssertionError("Malformed or conflicting envelope was accepted")
    return {"variant": variant, "checks": "pass", "invalid_cases": len(bad)}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--variant", choices=["a", "b"], default="a")
    parser.add_argument("--candidate", type=Path, default=HERE / "starter/exercise.py")
    args = parser.parse_args()
    print(json.dumps(check(args.candidate.resolve(), args.variant), indent=2))
