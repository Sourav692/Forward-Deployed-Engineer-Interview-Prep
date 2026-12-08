"""Explicit reviewed prerequisites for the independently selected I05 task."""

from pathlib import Path
from crash_course_tools import load_module

COURSE = Path(__file__).resolve().parents[3]
c = load_module(COURSE / "support.py")
