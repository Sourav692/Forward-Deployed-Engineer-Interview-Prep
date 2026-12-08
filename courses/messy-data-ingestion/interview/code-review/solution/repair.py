"""Reviewer reference: preserve each already validated scoped document."""

from pathlib import Path
from crash_course_tools import find_repo, load_module

COURSE = find_repo(Path(__file__)) / "courses/messy-data-ingestion"
chunks = load_module(COURSE / "sessions/06-chunking-export/lab/solution/exercise.py")


def prepare_rows(documents):
    return [row for document in documents for row in chunks.chunk_document(document)]
