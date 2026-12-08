import pytest

@pytest.mark.smoke
def test_launch_has_port(exercise):
    assert exercise.launch_spec()["port"]==8000

@pytest.mark.exercise
def test_reachable_interface(exercise):
    assert exercise.launch_spec()["host"]=="0.0.0.0"

@pytest.mark.exercise
def test_module_import(exercise):
    assert exercise.launch_spec()["module"]=="app.main:app"
