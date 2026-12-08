"""Explicit reviewed prerequisites. The candidate still owns chunking and CLI orchestration."""

from pathlib import Path
from crash_course_tools import load_module

COURSE = Path(__file__).resolve().parents[3]
c = load_module(COURSE / "support.py")
publish = load_module(COURSE / "sessions/05-validation-reruns/lab/solution/exercise.py")
schema = load_module(COURSE / "sessions/01-schema/lab/solution/exercise.py")
