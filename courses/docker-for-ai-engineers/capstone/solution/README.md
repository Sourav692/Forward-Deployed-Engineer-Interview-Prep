# Capstone reference

The reference packages the D04 checkpoint with locked dependencies and non-root signal-aware startup. Its complete Compose config supplies internal service DNS, probes, external storage, readonly facts and the isolated resource profile.

Run `uv run --locked --group docker python courses/docker-for-ai-engineers/capstone/verify.py --variant solution` from the repository root. Inspect actual responses, history counts, cleanup and engine resource state. The same evaluator selects a completed candidate without the reference file. No reference run establishes independent learner readiness.
