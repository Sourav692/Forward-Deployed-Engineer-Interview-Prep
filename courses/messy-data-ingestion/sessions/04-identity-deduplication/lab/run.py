"""Run the validated-record deduplication checkpoint, not the full ingestion CLI."""

import argparse
import json
from pathlib import Path

from crash_course_tools import load_exercise


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--variant", choices=("starter", "solution"), default="starter")
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    lab = Path(__file__).resolve().parent
    result = load_exercise(lab, variant=args.variant).deduplicate(json.loads((lab / "fixtures/documents.json").read_text()))
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(json.dumps(result, indent=2, ensure_ascii=False) + "\n")
    print(json.dumps(result["summary"], indent=2))
