"""Run the independent capstone acceptance suite on an explicit variant."""

import argparse
from pathlib import Path
import subprocess
import sys

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--variant", choices=("starter", "solution"), default="starter")
    args = parser.parse_args()
    course = Path(__file__).resolve().parents[1]
    tests = course / "sessions/06-capstone/lab/tests"
    raise SystemExit(
        subprocess.call(
            [
                sys.executable,
                "-m",
                "pytest",
                "-q",
                str(tests),
                "--variant",
                args.variant,
                "--import-mode=importlib",
            ]
        )
    )
