"""A selected lab runs the same behavior checks against either explicit variant."""

from pathlib import Path
import pytest

from . import load_exercise


def pytest_addoption(parser):
    parser.addoption("--variant", choices=("starter", "solution"), default="starter")


@pytest.fixture
def exercise(request):
    lab = Path(str(request.node.path)).resolve().parent.parent
    return load_exercise(lab, variant=request.config.getoption("--variant"))
