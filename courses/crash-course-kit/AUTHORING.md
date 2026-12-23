# Crash course authoring contract

The root environment and shared execution tools serve all three crash courses. Course-specific dependency groups are added when a runnable session requires them. Session folders do not have independent environments or hand-maintained requirements files. Container dependency exports, if needed later, must be generated from the applicable locked group and documented with the image build context.

## Session files and ownership

The default module-first format below applies unless a course explicitly declares the notebook-first mode described at the end of this document.

Each course root has a `course.json` curriculum map and a `README.md` overview. Session IDs and objective IDs remain stable. A session starts with a complete theory/lab pair and preserves its assigned source inventory. Initially all 16 session entries are planned. Change an entry to authored only when its files and actual validation evidence exist. The shared setup example is not one of those sessions.

```text
sessions/NN-topic/
  theory/
    README.md
    lesson.html
    lesson.manifest.json
  lab/
    README.md
    hints.md
    walkthrough.ipynb
    starter/exercise.py
    solution/exercise.py
    solution/README.md
    solution/walkthrough.ipynb
    fixtures/
    tests/conftest.py
    tests/test_exercise.py
```

Theory is complete in Markdown and HTML, and only Mermaid fences belong in theory. Lab Markdown carries commands and expected observations. The notebook imports Python modules, inspects intermediate state, and ends with an independent `.py` task. A runnable worked example can be reused from this kit, but its record-validation content must be replaced by the session's actual subject.

`exercise.py` is the selected entry module. Larger applications may have a course-level package with a unique name. Import that installed package normally. Do not rely on sibling modules being found through an incidental working directory or modify `sys.path` in notebooks. Keep session-specific exercise entry modules self-contained until a package is explicitly defined. Fixtures are read relative to the lab directory, never a workstation path.

`conftest.py` loads `crash_course_tools.pytest_plugin`. The `exercise` fixture selects the entry module using `--variant starter` or `--variant solution`. Tests marked `smoke` check a runnable scaffold. Tests marked `exercise` check the learner contract. Neither missing code nor assertions may trigger a fallback to the solution. Do not suppress independent exercise failures with skip or xfail.

## Source and correctness requirements

Inventory the source before rewriting, then assign output anchors in the course-content manifest. Claims introduced by the author need primary references or a clear illustrative label. Final technical-content review must compare the actual explanations, code, figures, and assessments, then repair findings. The source inventory is planning evidence and does not mark new content reviewed automatically.

Carry these inventory findings into implementation:

| Finding | Required action |
|---|---|
| F-01: timing | Measure pilot sessions and revise budgets instead of dropping required exercises. |
| F-02: Day 5 | Keep future queue/worker work outside the four-session core and disclose changed forward references. |
| F-03: JSON shape | Test arrays and null before accessing object fields in the initial HTTP server. |
| F-04: client fragment | Implement lifecycle, typed errors, and the declared deadline contract. Keep phase and total limits distinct. |
| F-05: normalization | Test actual newlines, Unicode, paragraphs, and indentation. Do not emit literal backslash-n separators accidentally. |
| F-06: chunk metadata | Specify missing ACL behavior and retain revision, timestamps, source, access scope, and chunking-policy identity. |
| F-07: accounting | Define blank lines, unreadable files, updated records, and disjoint record outcomes before asserting reconciliation. |
| F-08: Docker limits | Retain source qualifications about startup waits, pooling, timeouts, cache fallback, and invalidation. |
| F-09: authored additions | Identify notebooks, interview packs, and thresholds as additions. Validate their behavior and teaching. |

## Interview and capstone files

Use [the interview card template](templates/interview-card.md) for prompts and [the answer-key template](templates/answer-key.md) for separate reviewer guidance. Keep stable question IDs and objective mappings. The course inventory reserves 24 cards per course: eight mechanisms, six debugging cases, six design/tradeoff prompts, and four short coding tasks.

Each course's `interview/` holds `questions.md`, `answer-key.md`, `mock-interview.md`, `rubric.md`, and `scorecard-template.md`. Add executable coding or debugging files in task-specific subfolders. The [shared assessment rules](assessment/README.md) define exposure, evidence, the provisional gate and the scorecard consistency checker. Review defects must be reproducible or accompanied by sufficient evidence, and their keys must stay outside the candidate prompt.

Use [the capstone brief](templates/capstone.md) to define independent requirements, allowed assistance, observable checks, failure injection, and production limits. Keep the reference implementation separate. No capstone may require another course's solution unless it is the optional combined project.

## Completion gates

Run helper tests, explicit starter smoke checks, explicit reference behavior checks, and fresh-kernel checks for both notebooks. Verify the untouched starter's expected exercise failures once, then verify a completed learner variant without changing test expectations. Check manifests and local links, inspect offline HTML at mobile/desktop in light/dark with scripting disabled, and record actual results under `.website_spec/`.

Run staged notebook hygiene after staging relevant notebooks. The `Crash courses` workflow runs the Python tests and the release check on pull requests. Docker, notebook and browser checks are not in CI, so the task evidence must include their commands and results. A completed setup example does not satisfy any whole-course readiness threshold.

## Notebook-first integrations course

Resilient API Integrations declares `learning_format: notebook-first` in `course.json`. Its learner code lives in `notebooks/*.ipynb`, with separate answers in `solutions/*.ipynb`. The notebook is the maintained source for its application implementation. This exception replaces the module-only exercise rule and the prohibition on application code in notebook cells for this course. Other crash courses retain the default format.

Each notebook contains explanations, an inspectable example, marked exercise cells, immediate behavioural checks, a changed input, and explanation prompts. It runs independently with explicit earlier-lesson prerequisites. The current exercise must use its own in-memory definitions. A missing or unfinished candidate cannot select a reference. A smoke pass is not completion.

Export reusable earlier-lesson code from tagged solution cells with the course's `export_checkpoints.py`. Commit those generated modules and verify them with `--check`. Do not maintain separate handwritten Python answers. Python remains appropriate for services, shared infrastructure, behavioural checks, automation, and existing importable consumers.

Keep the original R01–R06 session and objective IDs. Phase and notebook identities are presentation metadata. Preserve old session paths for existing links and the combined project until those consumers migrate and a human pilot supports retiring them. Persistent resume is an optional extension with its own extended capstone gate; core pagination is in memory.

The crash-course workflow runs the new namespace contracts, solution notebooks, starter smoke notebooks, generated-export check, and extended capstone. Its original Python-session checks continue to protect compatibility. Follow the [integrations authoring notes](../resilient-api-integrations/AUTHORING.md) for commands and scope. Human usability, timings, and observed interview readiness require separate evidence.
