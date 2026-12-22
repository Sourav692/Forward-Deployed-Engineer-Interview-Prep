# R03: Retry a request within a clear budget

Objectives: R03-A and R03-B. The session combines theory, inspectable experiments, independent Python work and spoken practice. The 90-minute budget is provisional, and learner measurements remain deferred.

Your task is `jitter_delay` and `call_with_retry`: one bounded retry loop that respects method safety and the caller's budget.

## How the session folder is organized

```text
03-retries/
  README.md                this page
  theory/
    README.md              the lesson in Markdown
    lesson.html            the same lesson as offline HTML
    lesson.manifest.json   maps each source item to the lesson section that covers it
  lab/
    README.md              the task, commands and expected observations
    walkthrough.ipynb      learner notebook that imports your selected module and shows fixtures and intermediate state
    run.py                 terminal runner that prints the trace for `--variant starter` or `--variant solution`
    starter/exercise.py    your file: `jitter_delay` and `call_with_retry`
    fixtures/              fictional inputs the runner, notebook and tests read
      recovery.json        the scripted 503, 503, 200 sequence the runner replays
    scenarios.py           deterministic failure source and fake clock (no sleeping, no network)
    simulator.py           optional real local HTTP server for the same trace (stop it with Ctrl+C)
    hints.md               hints to open after a first attempt
    tests/                 behavior checks that load only the variant you select
      conftest.py          loads the shared plugin that adds `--variant`
      test_exercise.py     the main suite (`-m smoke` runs only the scaffold check)
      test_hint_hook.py    checks that R04 can plug a hint parser into this loop without changing its default
    solution/              reference answer, closed until you finish your attempt
      exercise.py          reference implementation
      README.md            why the reference makes each choice
      walkthrough.ipynb    the notebook run against the reference
  interview/
    questions.md           spoken-practice prompts for this session
    answer-key.md          model answers, read after you answer aloud
```

Every command below runs from the repository root. The tests, runner and notebook import exactly one variant: `starter` (your work) or `solution` (the reference). A missing starter raises an error. It never falls back to the reference.

## Work through the session in order

1. **Read the theory.** Open [theory/README.md](theory/README.md), or [lesson.html](theory/lesson.html) offline. Allow about 25 minutes.
2. **Set up once.** Follow the [shared setup](../../../crash-course-kit/README.md), then sync the environment:

   ```bash
   uv sync --locked --group integrations
   ```

3. **Read the task.** Open [lab/README.md](lab/README.md) for the interface, the rules the tests enforce and what each run should show. Look through `lab/fixtures/` so you know the inputs.
4. **Run the untouched starter.** The smoke check proves the scaffold loads. The runner shows the starter's wrong or missing behavior:

   ```bash
   uv run --locked --group integrations pytest -q courses/resilient-api-integrations/sessions/03-retries/lab/tests --variant starter -m smoke
   uv run --locked --group integrations python courses/resilient-api-integrations/sessions/03-retries/lab/run.py --variant starter
   ```

5. **Predict, then inspect.** Open the [learner notebook](lab/walkthrough.ipynb). Write down what you expect each cell to show before you run it.
6. **Implement.** Allow about 45 minutes. Edit [lab/starter/exercise.py](lab/starter/exercise.py). Keep the supplied interface and leave the tests unchanged.
7. **Run the full suite and the runner** until every check passes. The untouched starter fails these on purpose.

   ```bash
   uv run --locked --group integrations pytest -q courses/resilient-api-integrations/sessions/03-retries/lab/tests --variant starter
   uv run --locked --group integrations python courses/resilient-api-integrations/sessions/03-retries/lab/run.py --variant starter
   ```

   After each Python edit, restart the notebook kernel and run all cells again.
8. **Use hints only when stuck.** Open [lab/hints.md](lab/hints.md) after a real first attempt.
9. **Change one input and explain it.** Predict how a changed fixture value or method alters the result, test it, then explain the result aloud. The lab README names the experiments to try.
10. **Practice aloud.** Allow about 20 minutes. Answer [interview/questions.md](interview/questions.md) without notes, then compare with [interview/answer-key.md](interview/answer-key.md).
11. **Review the reference last.** Read [lab/solution/README.md](lab/solution/README.md), compare [lab/solution/exercise.py](lab/solution/exercise.py) with your file, and run the reference to see its trace:

    ```bash
    uv run --locked --group integrations python courses/resilient-api-integrations/sessions/03-retries/lab/run.py --variant solution
    ```

The session is complete when your starter passes the full suite and you can explain a changed input, a diagnosed failure and the stated limits. Running the notebook alone does not count. Keep personal notes and timings under the ignored `.crash-course-artifacts/learner/your-alias/` folder.

Return to the [course overview](../../README.md) for prerequisite order and setup.
