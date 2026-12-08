import pytest
from crash_course_tools import load_module


def test_checkpoint_exception_identity_and_path_isolation(tmp_path):
    first=tmp_path/"one.py";second=tmp_path/"two.py"
    first.write_text("class Error(Exception): pass\n")
    second.write_text("class Error(Exception): pass\n")
    a=load_module(first);b=load_module(first)
    assert a is b and a.Error is b.Error
    assert a.Error is not load_module(second).Error


def test_missing_checkpoint_never_uses_other_file(tmp_path):
    (tmp_path/"solution.py").write_text("value = 1\n")
    with pytest.raises(FileNotFoundError):load_module(tmp_path/"missing.py")


def test_failed_checkpoint_does_not_poison_cache(tmp_path):
    p=tmp_path/"broken.py";p.write_text("raise RuntimeError('broken')\n")
    with pytest.raises(RuntimeError):load_module(p)
    p.write_text("value = 'repaired'\n")
    assert load_module(p).value=='repaired'
