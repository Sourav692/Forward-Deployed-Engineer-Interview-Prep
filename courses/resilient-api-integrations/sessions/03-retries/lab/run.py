"""Inspect the scripted retry trace from the terminal."""

import argparse
import json
from pathlib import Path

from crash_course_tools import load_exercise
from scenarios import FakeClock, ScriptedSender


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--variant", choices=("starter", "solution"), default="starter")
    args = parser.parse_args()
    lab = Path(__file__).resolve().parent
    exercise = load_exercise(lab, variant=args.variant)
    clock = FakeClock()
    sender = ScriptedSender(json.loads((lab / "fixtures/recovery.json").read_text()), clock)
    events = []
    result = exercise.call_with_retry(sender, clock=clock, sleep=clock.sleep,
                                      uniform=lambda a, b: b / 2, events=events)
    print(json.dumps({"status": result.status_code, "calls": len(sender.calls), "waits": clock.waits, "events": events}, indent=2))
