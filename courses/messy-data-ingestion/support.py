"""Supplied earlier checkpoints and course-level file evidence helpers.

Later sessions explicitly reuse these reviewed reference modules. Candidate
loading never falls back to its own solution. Raw files are not transformed.
"""

from datetime import datetime, timezone
import hashlib
from pathlib import Path
from crash_course_tools import load_module

COURSE = Path(__file__).resolve().parent
parse = load_module(COURSE / "sessions/02-parsing/lab/solution/exercise.py")
normalize = load_module(COURSE / "sessions/03-normalization/lab/solution/exercise.py")
identity = load_module(
    COURSE / "sessions/04-identity-deduplication/lab/solution/exercise.py"
)


def utc_now():
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def hashes(directory):
    """Hash the flat input file set incrementally. None records an unreadable file."""
    result = {}
    for path in sorted(Path(directory).iterdir()):
        if not path.is_file():
            continue
        digest = hashlib.sha256()
        try:
            with path.open("rb") as handle:
                while block := handle.read(65536):
                    digest.update(block)
            result[path.name] = digest.hexdigest()
        except OSError:
            result[path.name] = None
    return result
