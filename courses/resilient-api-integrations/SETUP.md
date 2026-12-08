# Run the integrations course

Use the repository root and its Python 3.12 environment. Follow the [shared setup](../crash-course-kit/README.md) to install uv and select the root `.venv` kernel. No separate environment or requirements file belongs in a session.

```bash
uv sync --locked --group integrations
uv run --locked --group integrations crash-course doctor
```

The core needs no Docker engine, external API key or account. The tokens in the fictional simulator are public fixture values. Complete the shared diagnostic and HTTP bridge before R01 if needed. Know what 200, 401, 403, 429 and 503 mean before diagnosing the supplied traces.

Each lab lists commands selecting `--variant starter`. Work there. A smoke check proves the scaffold runs. The full suite checks the independent task. Use `--variant solution` only for explicit reference review. The loader never falls back from a missing candidate to reference code.

Notebooks import the same Python modules as terminal checks. Run a fresh kernel from any directory within the repository:

```bash
uv run --locked --group integrations crash-course notebook courses/resilient-api-integrations/sessions/01-contracts/lab/walkthrough.ipynb
```

Executed copies go to ignored `.crash-course-artifacts/notebooks/`. Committed notebooks contain no outputs or install cells. Restart the kernel after Python edits. `load_module` caches supplied checkpoints by resolved file to keep exception identity stable. `load_exercise` still selects exactly the requested candidate/reference entry.

For manual physical HTTP inspection, start the course simulator in a separate terminal:

```bash
uv run --locked --group integrations python courses/resilient-api-integrations/simulator.py --port 18806 --scenario courses/resilient-api-integrations/sessions/06-capstone/lab/fixtures/scenario.json
```

It listens only on loopback. Stop it with Ctrl+C. Choose another port if occupied instead of stopping an unrelated service. Restarting resets process-local tickets and idempotency state. `TicketService.reset_sequences()` resets fault queues without deleting that in-process state. Deterministic MockTransport supports named network-fault fixtures. The real server implements delayed read/lost-response cases. Other named transport fixtures return a labelled 503 because a server cannot manufacture a client's connect-timeout condition after accepting its request.

All reference behavior checks can run together:

```bash
uv run --locked --group integrations pytest -q courses/resilient-api-integrations/sessions/*/lab/tests --variant solution --import-mode=importlib
```

These are authored-course checks, not a learner score. Keep real timing and assistance records separate using [the measurement instructions](MEASUREMENTS.md).
