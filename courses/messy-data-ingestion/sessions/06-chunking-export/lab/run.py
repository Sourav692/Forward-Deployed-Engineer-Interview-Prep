"""Run the explicitly selected ingestion CLI candidate."""

import argparse
from pathlib import Path
from crash_course_tools import load_exercise

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__, add_help=False)
    parser.add_argument("--variant", choices=("starter", "solution"), default="starter")
    args, remaining = parser.parse_known_args()
    exercise = load_exercise(Path(__file__).resolve().parent, variant=args.variant)
    raise SystemExit(exercise.main(remaining))
