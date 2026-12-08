"""Inspect the selected task without substituting reference logic."""

import argparse
import json
from pathlib import Path
from crash_course_tools import load_module

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--variant", choices=("starter", "solution"), default="starter")
    args = parser.parse_args()
    lab = Path(__file__).resolve().parent
    experiments = load_module(lab.parents[2] / "experiments.py")
    print(
        json.dumps(experiments.observe(lab, args.variant), indent=2, ensure_ascii=False)
    )
