"""Shared lab loading for explicit starter and solution selection."""

from hashlib import sha256
import importlib.util
from pathlib import Path
import sys
from types import ModuleType


def find_repo(start: Path | None = None) -> Path:
    """Find the course repository from the notebook or terminal working directory."""
    current = (start or Path.cwd()).resolve()
    for candidate in (current, *current.parents):
        if (candidate / "courses/crash-course-kit/src/crash_course_tools").is_dir():
            return candidate
    raise FileNotFoundError("Start inside the course repository.")


def load_exercise(lab: Path, *, variant: str = "starter") -> ModuleType:
    """Load exactly one exercise file. Missing starter files never use solutions."""
    if variant not in {"starter", "solution"}:
        raise ValueError("variant must be 'starter' or 'solution'")
    path = (lab / variant / "exercise.py").resolve()
    if not path.is_file():
        raise FileNotFoundError(f"Selected {variant} file does not exist: {path}")
    name = "crash_exercise_" + sha256(str(path).encode()).hexdigest()[:16]
    spec = importlib.util.spec_from_file_location(name, path)
    if spec is None or spec.loader is None:
        raise ImportError(f"Cannot load {path}")
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    try:
        spec.loader.exec_module(module)
    except BaseException:
        sys.modules.pop(name, None)
        raise
    return module


def load_module(path: Path) -> ModuleType:
    """Load a supplied checkpoint once per resolved file, keeping exception identity.

    This does not select or fall back to a solution. Restart a notebook kernel
    after editing a cached checkpoint; learner exercises use load_exercise.
    """
    path = Path(path).resolve()
    if not path.is_file():
        raise FileNotFoundError(f"Checkpoint module does not exist: {path}")
    name = "crash_checkpoint_" + sha256(str(path).encode()).hexdigest()[:20]
    if name in sys.modules:
        return sys.modules[name]
    spec = importlib.util.spec_from_file_location(name, path)
    if spec is None or spec.loader is None:
        raise ImportError(f"Cannot load checkpoint: {path}")
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    try:
        spec.loader.exec_module(module)
    except BaseException:
        sys.modules.pop(name, None)
        raise
    return module
