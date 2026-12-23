"""Notebook implementations satisfy the contracts; blank work cannot pass."""

import json
from pathlib import Path
import subprocess
import sys

import pytest

from integrations_course import COURSE, physical_timeout_probe
from integrations_course.checks import check, check_extended
from integrations_course.verification import definition_namespace


@pytest.mark.parametrize('path',sorted((COURSE/'solutions').glob('0[1-9]*.ipynb')),ids=lambda p:p.stem)
def test_solution_definitions(path):
    report=check(path.name[:2],definition_namespace(path),strict=True,verbose=False)
    assert report['complete'] and report['passed']==report['total']


@pytest.mark.parametrize('path',sorted((COURSE/'notebooks').glob('0[1-9]*.ipynb')),ids=lambda p:p.stem)
def test_unfinished_work_fails_the_completion_gate(path):
    namespace=definition_namespace(path)
    report=check(path.name[:2],namespace,verbose=False)
    assert report['complete'] is False and report['passed']<report['total']
    with pytest.raises(AssertionError,match='incomplete'):
        check(path.name[:2],namespace,strict=True,verbose=False)


def test_missing_candidate_does_not_fall_back_to_a_reference(tmp_path):
    with pytest.raises(FileNotFoundError):
        definition_namespace(tmp_path/'missing.ipynb')


def test_wrong_notebook_implementation_cannot_pass_using_prerequisites():
    path=COURSE/'solutions/07_ticket_client_capstone.ipynb'
    namespace=definition_namespace(path)
    namespace['IntegrationClient'].request_json=lambda *args,**kwargs:{'id':'1','title':'Fake','status':'open'}
    assert check('07',namespace,verbose=False)['complete'] is False


def test_explicit_completed_learner_copy_uses_its_cell_definitions(tmp_path):
    reference=json.loads((COURSE/'solutions/05_pagination.ipynb').read_text())
    candidate=json.loads((COURSE/'notebooks/05_pagination.ipynb').read_text())
    completed=[cell for cell in reference['cells'] if 'exercise' in cell['metadata'].get('tags',[])]
    position=0
    for cell in candidate['cells']:
        if 'exercise' in cell['metadata'].get('tags',[]):
            cell['source']=completed[position]['source'];position+=1
    path=tmp_path/'my-pagination.ipynb'
    path.write_text(json.dumps(candidate))
    assert check('05',definition_namespace(path),strict=True,verbose=False)['complete']


def test_extended_capstone_combines_explicit_namespaces():
    check_extended(
        definition_namespace(COURSE/'solutions/07_ticket_client_capstone.ipynb'),
        definition_namespace(COURSE/'solutions/08_resumable_checkpoints.ipynb'),
    )


def test_notebook_prerequisites_are_generated_from_the_solutions():
    subprocess.run([sys.executable,str(COURSE/'export_checkpoints.py'),'--check'],check=True)


def test_physical_read_timeout_closes_its_server():
    assert physical_timeout_probe()=={'observed':'ReadTimeout','calls':1}


def test_curriculum_has_four_phases_and_complete_objective_mapping():
    course=json.loads((COURSE/'course.json').read_text())
    assert len(course['phases'])==4
    assert sum(len(phase['notebooks']) for phase in course['phases'])==7
    expected={objective for session in course['sessions'] for objective in session['objectives']}
    mapped={objective for notebook in course['notebooks'] for objective in notebook['objectives']}
    assert expected<=mapped
    names=set()
    for notebook in course['notebooks']:
        assert notebook['id'] not in names
        names.add(notebook['id'])
        assert (COURSE/notebook['path']).is_file()
        assert (COURSE/notebook['solution']).is_file()


def test_new_infrastructure_does_not_select_any_legacy_exercise():
    subprocess.run([sys.executable,'-c',
        'import sys; import integrations_course; '
        'assert not any(name.startswith("crash_exercise_") for name in sys.modules)'],check=True)
