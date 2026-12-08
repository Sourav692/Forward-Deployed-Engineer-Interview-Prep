# Review an unfamiliar Compose deployment

This cumulative drill reuses D-Q13/D-Q24 and objectives D03-A/B, D04-A/B, and X-02. Use 20 minutes inside the mock or as separate practice. Keep solution/ closed. Select only A or B before the attempt. A has a routing/readiness defect. B has a readiness/history-ownership defect. Both refer to the earlier local application image, not a new implementation.

The probe runs docker compose config --format json on the selected file. It gathers the resolved model without starting services, creating volumes or running cleanup. The project directory is fixed to this code-review folder, so a copied candidate inside your ignored attempt directory resolves the supplied env/fixture paths consistently.

From the repository root:

```bash
uv run --locked --group docker python courses/docker-for-ai-engineers/interview/code-review/probe.py --variant a
uv run --locked --group docker python courses/docker-for-ai-engineers/interview/code-review/probe.py --variant a --check
```

The second command exits 1 on the planted input. Use --variant b for the alternate. Retain the resolved requirement failures before editing. Copy the selected YAML to an ignored attempt directory and repair that candidate, then pass --candidate with its path and --check. Preserve service ports, non-root user, health ordering and externally owned history. Do not create a passing result by deleting/reinitialising history or dropping a required check.

Explain which namespace owns localhost, which database directory owns persistent state, and why a process-only health probe does not establish dependency readiness. Add a regression for the changed boundary. Compose validation proves the selected model satisfies this narrow contract. Use the existing capstone runtime observations for actual DNS, HTTP, history recreation and shutdown evidence.

The fictional password in the earlier .env.example is teaching configuration. Keep real credentials outside submitted configuration/evidence. No command here permits docker system prune, volume removal, or changing another project's resources. After submission, read [the separate repair key](solution/README.md).
