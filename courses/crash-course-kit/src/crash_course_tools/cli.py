"""Setup diagnostics, fresh-kernel execution, and scoped notebook hygiene."""

import argparse
import json
import os
from pathlib import Path
import shlex
import subprocess
import sys
import tempfile

from . import find_repo

COURSE_ROOTS = (
    "courses/crash-course-kit",
    "courses/docker-for-ai-engineers",
    "courses/resilient-api-integrations",
    "courses/messy-data-ingestion",
)


def doctor():
    root = find_repo()
    assert sys.version_info[:2] == (3, 12), "Use the locked Python 3.12 environment."
    assert Path(sys.prefix).resolve() == (root / ".venv").resolve(), "Run with uv run from the repository root."
    for name in ("pytest", "nbclient", "nbformat", "ipykernel", "markdown", "yaml"):
        __import__(name)
    with tempfile.TemporaryDirectory(prefix="crash-course-diagnostic-") as temporary:
        path = Path(temporary) / "record.json"
        path.write_text('{"ticket": "local-example"}')
        assert json.loads(path.read_text())["ticket"] == "local-example"
    try:
        json.loads("broken")
    except json.JSONDecodeError:
        pass
    else:
        raise AssertionError("JSON exception diagnostic failed")
    print("PASS: Python 3.12, root environment, helper imports, file/JSON, and exception handling.")
    print("CRASH_COURSE_DIAGNOSTIC:", os.environ.get("CRASH_COURSE_DIAGNOSTIC", "not set"))
    print("Bridge self-check: explain 200, 401, 403, 429, and 503 before the integrations course.")


def execute_notebook(path: Path):
    import nbformat
    from nbclient import NotebookClient
    from jupyter_client import KernelManager
    from jupyter_client.kernelspec import KernelSpecManager

    root = find_repo()
    path = path.resolve()
    if not path.is_relative_to(root / "courses"):
        raise ValueError("Select a notebook inside this repository's courses directory.")
    notebook = nbformat.read(path, as_version=4)
    nbformat.validate(notebook)
    # A private kernelspec uses this interpreter. No user kernel is registered.
    with tempfile.TemporaryDirectory(prefix="crash-course-kernel-") as temporary:
        kernel_root = Path(temporary)
        kernel = kernel_root / "fde-crash-courses"
        kernel.mkdir()
        (kernel / "kernel.json").write_text(json.dumps({
            "argv": [sys.executable, "-m", "ipykernel_launcher", "-f", "{connection_file}"],
            "display_name": "Crash courses (private check)", "language": "python",
        }))
        manager = KernelManager(
            kernel_name="fde-crash-courses",
            kernel_spec_manager=KernelSpecManager(kernel_dirs=[str(kernel_root)]),
        )
        try:
            NotebookClient(
                notebook, km=manager, timeout=60, allow_errors=False,
                resources={"metadata": {"path": str(path.parent)}},
            ).execute()
        finally:
            if manager.has_kernel:
                manager.shutdown_kernel(now=True)
            manager.cleanup_resources()
    output = root / ".crash-course-artifacts/notebooks" / path.relative_to(root)
    output.parent.mkdir(parents=True, exist_ok=True)
    nbformat.write(notebook, output)
    print(f"PASS: fresh kernel executed {path.relative_to(root)}")
    print(f"Executed copy: {output.relative_to(root)}")


def setup_filter():
    root = find_repo()
    command = shlex.join(["uv", "run", "--locked", "--no-sync", "--project", str(root), "nbstripout"])
    for key, value in (
        ("filter.crash-notebook.clean", command),
        ("filter.crash-notebook.smudge", "cat"),
        ("filter.crash-notebook.required", "true"),
    ):
        subprocess.run(["git", "config", "--local", key, value], cwd=root, check=True)
    print("Configured the local filter for the four scoped notebook directories.")


def check_notebooks(staged: bool):
    import nbformat

    root = find_repo()
    if staged:
        result = subprocess.run(
            ["git", "ls-files", "-z", "--", *COURSE_ROOTS], cwd=root,
            check=True, capture_output=True,
        )
        files = [Path(p.decode()) for p in result.stdout.split(b"\0") if p.endswith(b".ipynb")]
    else:
        files = [p.relative_to(root) for folder in COURSE_ROOTS for p in (root / folder).rglob("*.ipynb")]
    if not files:
        raise ValueError("No scoped notebooks found; this is not a notebook hygiene pass.")
    for path in files:
        if staged:
            raw = subprocess.run(["git", "show", f":{path.as_posix()}"], cwd=root, check=True, capture_output=True, text=True).stdout
        else:
            raw = (root / path).read_text()
        notebook = nbformat.reads(raw, as_version=4)
        nbformat.validate(notebook)
        for cell in notebook.cells:
            if cell.cell_type == "code":
                assert not cell.outputs and cell.execution_count is None, f"Stored output in {path}"
            assert not any(token in cell.source for token in ("!pip install", "%pip install", "!uv pip install", "google.colab")), f"Notebook install or hosted-only code in {path}"
    print(f"PASS: {len(files)} {'staged' if staged else 'authored'} notebooks have no outputs or install cells.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("doctor")
    run = commands.add_parser("notebook")
    run.add_argument("path", type=Path)
    commands.add_parser("setup-filter")
    hygiene = commands.add_parser("check-notebooks")
    hygiene.add_argument("--staged", action="store_true")
    args = parser.parse_args()
    if args.command == "doctor":
        doctor()
    elif args.command == "notebook":
        execute_notebook(args.path)
    elif args.command == "setup-filter":
        setup_filter()
    else:
        check_notebooks(args.staged)
