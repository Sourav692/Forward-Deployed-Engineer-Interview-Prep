from pathlib import Path

import pytest

from crash_course_tools import find_repo, load_exercise


def test_missing_starter_does_not_load_existing_solution(tmp_path):
    (tmp_path / "solution").mkdir()
    (tmp_path / "solution/exercise.py").write_text("raise RuntimeError('solution was loaded')")
    with pytest.raises(FileNotFoundError, match="Selected starter"):
        load_exercise(tmp_path)


def test_variants_stay_distinct_in_the_same_process(tmp_path):
    for variant in ("starter", "solution"):
        (tmp_path / variant).mkdir()
        (tmp_path / variant / "exercise.py").write_text(f"VALUE = {variant!r}")
    assert load_exercise(tmp_path).VALUE == "starter"
    assert load_exercise(tmp_path, variant="solution").VALUE == "solution"
    assert load_exercise(tmp_path).VALUE == "starter"


def test_invalid_variant_is_rejected(tmp_path):
    with pytest.raises(ValueError):
        load_exercise(tmp_path, variant="../../solution")


def test_repo_discovery_from_nested_notebook_directory():
    root = find_repo()
    assert find_repo(root / "courses/crash-course-kit/examples") == root
