"""Explicit candidate selection and fresh-kernel notebook verification."""

import argparse
import json
from pathlib import Path
import tempfile
import sys

from integrations_course import COURSE


def definition_namespace(path):
    """Load only tagged teaching definitions for author tests and an explicit extension.

    This never executes another notebook's demonstrations or chooses a fallback.
    It intentionally accepts a selected learner copy outside the course folder.
    """
    path=Path(path).resolve()
    notebook=json.loads(path.read_text())
    namespace={'__name__':'selected_notebook'}
    count=0
    for cell in notebook['cells']:
        if cell['cell_type']=='code' and 'export' in cell.get('metadata',{}).get('tags',[]):
            exec(compile(''.join(cell['source']),str(path),'exec'),namespace)
            count+=1
    if not count:
        raise ValueError(f'No tagged definitions in the selected notebook: {path}')
    return namespace


def execute(path, *, smoke=False, capstone=None):
    import nbformat
    from nbclient import NotebookClient
    from jupyter_client import KernelManager
    from jupyter_client.kernelspec import KernelSpecManager
    from crash_course_tools import find_repo

    path=Path(path).resolve()
    notebook=nbformat.read(path,as_version=4)
    nbformat.validate(notebook)
    lesson=notebook.metadata.get('integrations_course',{}).get('lesson')
    if path.name[:2]!='00' and lesson not in {f'{i:02d}' for i in range(1,10)}:
        raise ValueError('Selected notebook has no recognised lesson identity')
    if capstone and (lesson!='08' or smoke):
        raise ValueError('Extended verification needs a completed checkpoint notebook 08')
    if lesson and not smoke:
        notebook.cells.append(nbformat.v4.new_code_cell(
            f'from integrations_course.checks import check as _verify_check\n'
            f'_verify_check({lesson!r}, globals(), strict=True)'))
    if capstone:
        notebook.cells.append(nbformat.v4.new_code_cell(
            'from integrations_course.verification import definition_namespace\n'
            'from integrations_course.checks import check_extended\n'
            f'check_extended(definition_namespace({str(Path(capstone).resolve())!r}), globals())'))
    root=find_repo()
    with tempfile.TemporaryDirectory(prefix='integrations-kernel-') as directory:
        kernels=Path(directory)
        spec=kernels/'integrations-check'
        spec.mkdir()
        (spec/'kernel.json').write_text(json.dumps({
            'argv':[sys.executable,'-m','ipykernel_launcher','-f','{connection_file}'],
            'display_name':'Integrations course check','language':'python'}))
        manager=KernelManager(kernel_name='integrations-check',
            kernel_spec_manager=KernelSpecManager(kernel_dirs=[str(kernels)]))
        try:
            NotebookClient(notebook,km=manager,timeout=60,allow_errors=False,
                resources={'metadata':{'path':str(root)}}).execute()
        finally:
            if manager.has_kernel:
                manager.shutdown_kernel(now=True)
            manager.cleanup_resources()
    # Keep evidence outside authored notebooks, including personal candidate copies.
    output=root/'.crash-course-artifacts/integrations'/('smoke' if smoke else 'complete')/path.parent.name/path.name
    output.parent.mkdir(parents=True,exist_ok=True)
    nbformat.write(notebook,output)
    print(f"PASS: {'smoke only (not completion)' if smoke else 'behaviour checks'}: {path.name}",flush=True)
    if capstone:
        print('PASS: extended milestone uses the selected capstone and checkpoint notebooks', flush=True)
    return output


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--variant',choices=['starter','solution'],default='starter')
    parser.add_argument('--notebook',type=Path,help='Explicit edited notebook or personal candidate copy')
    parser.add_argument('--smoke',action='store_true',help='Execute demonstrations without requiring completed exercises')
    parser.add_argument('--extended',action='store_true',help='Combine checkpoint and explicitly selected capstone work')
    parser.add_argument('--capstone',type=Path,help='Candidate notebook 07 for extended verification')
    args=parser.parse_args()
    folder=COURSE/('solutions' if args.variant=='solution' else 'notebooks')
    if args.extended:
        if args.smoke:
            parser.error('--extended cannot be combined with --smoke')
        if args.notebook and not args.capstone:
            parser.error('Supply --capstone explicitly when checking an edited checkpoint notebook')
        checkpoint=args.notebook or folder/'08_resumable_checkpoints.ipynb'
        capstone=args.capstone or folder/'07_ticket_client_capstone.ipynb'
        execute(checkpoint,capstone=capstone)
    else:
        if args.capstone:
            parser.error('--capstone requires --extended')
        paths=[args.notebook] if args.notebook else sorted(folder.glob('*.ipynb'))
        if not paths:
            parser.error('No notebooks found for the selected variant')
        for path in paths:
            execute(path,smoke=args.smoke)


if __name__=='__main__':
    main()
