"""Run the independent CLI/chunk acceptance suite against an explicit candidate."""

import argparse
from pathlib import Path
import subprocess
import sys

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--variant", choices=("starter", "solution"), default="starter")
    args = parser.parse_args()
    tests = (
        Path(__file__).resolve().parents[1] / "sessions/06-chunking-export/lab/tests"
    )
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
            ]
        )
    )
