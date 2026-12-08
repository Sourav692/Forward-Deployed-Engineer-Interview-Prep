"""Reviewer reference: preserve each already validated scoped document."""

from pathlib import Path
from crash_course_tools import load_module

COURSE = Path(__file__).resolve().parents[3]
chunks = load_module(COURSE / "sessions/06-chunking-export/lab/solution/exercise.py")


def prepare_rows(documents):
    return [row for document in documents for row in chunks.chunk_document(document)]
