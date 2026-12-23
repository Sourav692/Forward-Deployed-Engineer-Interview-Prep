# Author the Notebook Course

The default learner route has setup, seven core notebooks grouped into four phases, and two optional notebooks. `course.json` owns their order and stable objective mappings. The six earlier session folders remain supplementary and support importable compatibility consumers. Do not remove them as part of a notebook-only edit.

## Own the Current Implementation in Cells

Edit the learner notebook and its matching reference under `notebooks/` and `solutions/`. The marked exercise cells define the functions or classes under assessment. Test them through their live notebook namespace. The `check` cell prints failed observations and returns a completion report. Fresh-kernel completion verification independently reruns the contract; it does not trust a notebook's own report variable.

Reference notebooks also answer prediction, variation, explanation, and decision-record prompts. Put those answers in separate worked sections after the attempt prompts, with runnable changed-input examples and expected observations where appropriate. Keep these cells outside the `export` tags so personal practice examples never enter the generated prerequisites. The setup reference covers its prerequisite questions separately from the nine assessed lessons. Personal study time and assistance must be recorded by the learner, not invented in an answer key.

Tagged `export` cells contain definition imports, supplied shells, and application definitions needed by another lesson. Keep demonstrations and personal observations out of these cells. `exercise` identifies the learner-owned definitions. `supplied` identifies already taught setup. Keep cell IDs stable when revising content, and preserve notebook and cell metadata.

Later notebooks import explicitly supplied prerequisites generated from reference notebook code. They never import the current exercise's answer. The capstone's `Operations` shell supplies configuration and previously taught read/create/page interfaces. The selected notebook owns final request orchestration and schema adaptation. The verification tests include a deliberately wrong orchestration to catch accidental bypasses.

## Export Earlier-Lesson Prerequisites

After changing a reference definition, run from the repository root:

```bash
uv run --locked --group integrations python courses/resilient-api-integrations/export_checkpoints.py
uv run --locked --group integrations python courses/resilient-api-integrations/export_checkpoints.py --check
```

Commit the resulting modules under `support/integrations_course/checkpoints/`. Their maintained source is the reference notebook. Do not hand-edit generated modules. The fictional service, safe-value validators, and original importable lab interfaces remain shared infrastructure. Do not create a second handwritten answer for each notebook.

## Validate Changed Lessons

```bash
uv run --locked --group integrations pytest -q courses/resilient-api-integrations/tests
uv run --locked --group integrations python courses/resilient-api-integrations/verify.py --variant solution
uv run --locked --group integrations python courses/resilient-api-integrations/verify.py --variant starter --smoke
uv run --locked --group integrations python courses/resilient-api-integrations/verify.py --variant solution --extended
uv run --locked --group integrations crash-course check-notebooks
```

The tests execute tagged definitions from all nine reference and learner notebooks. Every complete reference must pass its contract. Every untouched learner must fail completion. A separate completed learner copy proves the gate uses edited cells. Real socket probes test physical read timeouts separately from fake-clock scheduling.

Keep the legacy compatibility checks passing when changing shared contracts:

```bash
uv run --locked --group integrations pytest -q --import-mode=importlib courses/resilient-api-integrations/sessions/*/lab/tests --variant solution
uv run --locked --group integrations pytest -q --import-mode=importlib courses/resilient-api-integrations/sessions/*/lab/tests --variant starter -m smoke
uv run --locked --group integrations pytest -q courses/combined-project/lab/tests --variant solution
```

Run the repository's content checks from `site/` after documentation changes. No website sync or route registration is needed for this local course. The shared release builder reads committed `HEAD`; it does not package working-tree edits. Check local links before committing and build the release only when the intended snapshot is committed.

## Preserve the Scope and Evidence

`coverage.json` maps source teaching units to their new lesson, behavioural evidence, and retained deeper source. Core pagination is in memory. Notebook 08 and the extended capstone own persistent resume. Notebook 09 and the existing interview pack own interview practice. Do not report a core pass as evidence for the extended contract or an independent human assessment.

The notebooks preserve the service's limited teaching contracts. HTTPX phase timeouts do not enforce a hard total deadline. Adding an idempotency header does not establish provider support. Atomic replacement does not establish power-loss durability or concurrent-writer safety. Local quota waits do not coordinate a fleet. By default, the simulator keeps state in its own process. The introductory HTTPX notebook opts into SQLite to inspect persistent tickets and request history.

Human timing, a usability pilot, and observed interview calibration remain pending. Record actual findings separately from automated results. Generated files and passing tests do not establish teaching quality by themselves.
