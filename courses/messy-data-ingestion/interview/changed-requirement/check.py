"""Check alias conflicts and carry the migrated scope through the reviewed chunker."""

import argparse
from copy import deepcopy
import json
from pathlib import Path
from crash_course_tools import load_module

HERE = Path(__file__).resolve().parent
review = load_module(HERE.parent / "code-review/probe.py")
# Explicit, supplied earlier checkpoint. It is not this exercise's implementation.
chunker = load_module(HERE.parents[1] / "sessions/06-chunking-export/lab/solution/exercise.py")


def check(candidate, variant):
    adapt = load_module(candidate).adapt
    text_alias, acl_alias = ("body", "access_groups") if variant == "a" else ("content", "readers")
    original = review.documents()
    converted = []
    for row in original:
        source = deepcopy(row)
        source[text_alias] = source.pop("text")
        access = source.pop("acl")
        source[acl_alias] = access if variant == "a" else " | ".join(access)
        before = deepcopy(source)
        result = adapt(source, variant=variant)
        assert source == before, "Raw source record was changed"
        assert result == row, "Canonical meaning, metadata, and identity must survive"
        converted.extend(chunker.chunk_document(result))
        result["acl"].append("mutation-probe")
        assert source == before, "Nested access metadata aliases the source"
        same = deepcopy(source)
        same["text"], same["acl"] = row["text"], row["acl"]
        assert adapt(same, variant=variant) == row
    assert len(converted) == 2 and len({item["doc_id"] for item in converted}) == 2
    membership = deepcopy(before)
    membership[acl_alias] = ["z", "a", "z"] if variant == "a" else " z | a | z "
    membership["acl"] = ["a", "z"]
    assert adapt(membership, variant=variant)["acl"] == ["a", "z"]
    source = deepcopy(before)
    invalid = [None, []]
    for key, value in [(text_alias, ""), (text_alias, 12), ("text", "conflicting text"), (acl_alias, [] if variant == "a" else ""), ("acl", ["wrong-principal"]), (acl_alias, [""] if variant == "a" else "alpha||beta")]:
        row = deepcopy(source)
        row[key] = value
        invalid.append(row)
    absent = deepcopy(source)
    del absent[acl_alias]
    invalid.append(absent)
    absent_text = deepcopy(source)
    del absent_text[text_alias]
    invalid.append(absent_text)
    wrong_type = deepcopy(source)
    wrong_type[acl_alias] = "unapproved-encoding" if variant == "a" else ["unapproved-encoding"]
    invalid.append(wrong_type)
    for row in invalid:
        try:
            adapt(row, variant=variant)
        except ValueError:
            pass
        else:
            raise AssertionError("Ambiguous text or access was accepted")
    return {"variant": variant, "checks": "pass", "invalid_cases": len(invalid), "scoped_chunks": len(converted)}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--variant", choices=["a", "b"], default="a")
    parser.add_argument("--candidate", type=Path, default=HERE / "starter/exercise.py")
    args = parser.parse_args()
    print(json.dumps(check(args.candidate.resolve(), args.variant), indent=2))
