"""Export earlier-lesson prerequisites from authoritative solution notebook cells."""

import argparse
import ast
import json
from pathlib import Path

COURSE = Path(__file__).resolve().parent
EXPORTS = {
    "02_a_small_reusable_client": "client",
    "03_bounded_retries": "retries",
    "04_rate_limits_and_retry_after": "hints",
    "05_pagination": "pagination",
    "06_safe_writes_and_diagnostics": "writes",
    "08_resumable_checkpoints": "resume",
}


def export(check=False):
    stale = []
    for name, module in EXPORTS.items():
        source = COURSE / "solutions" / f"{name}.ipynb"
        notebook = json.loads(source.read_text())
        cells = [
            "".join(cell["source"]).rstrip()
            for cell in notebook["cells"]
            if cell["cell_type"] == "code"
            and "export" in cell.get("metadata", {}).get("tags", [])
        ]
        if not cells:
            raise ValueError(f"No export cells in {source}")
        result = f'# Generated from solutions/{name}.ipynb. Do not edit.\n\n' + "\n\n".join(cells) + "\n"
        target = COURSE / "support/integrations_course/checkpoints" / f"{module}.py"
        if check:
            if not target.exists() or target.read_text() != result:
                stale.append(str(target.relative_to(COURSE)))
        else:
            target.write_text(result)
    # The legacy common module also selects a retry answer. Export only its
    # infrastructure definitions so a new notebook never imports its own answer.
    source = (COURSE / "common.py").read_text()
    nodes = ast.parse(source).body
    selected = []
    for node in nodes:
        if isinstance(node, ast.Expr) and isinstance(node.value, ast.Constant):
            continue
        if isinstance(node, ast.ImportFrom) and node.module == "crash_course_tools":
            continue
        if isinstance(node, ast.Assign) and any(
            isinstance(target, ast.Name) and target.id in {"COURSE", "retry"}
            for target in node.targets
        ):
            continue
        selected.append(ast.get_source_segment(source, node))
    result = '# Generated infrastructure from common.py; no exercise selection. Do not edit.\n\n' + "\n\n".join(selected) + "\n"
    target = COURSE / "support/integrations_course/contracts.py"
    if check:
        if not target.exists() or target.read_text() != result:
            stale.append(str(target.relative_to(COURSE)))
    else:
        target.write_text(result)
    if stale:
        raise SystemExit("Stale notebook prerequisites: " + ", ".join(stale))
    print(f"PASS: {len(EXPORTS)} notebook prerequisites and shared contracts {'match' if check else 'written'}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    export(parser.parse_args().check)
