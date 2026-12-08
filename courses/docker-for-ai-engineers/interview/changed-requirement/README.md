# Change the deployment boundary

This task reuses D-Q22/D-Q24 and objectives D02-B, D04-A/B, and X-02. Allow 20 minutes during the cumulative mock. The healthy [base model](base.yaml) is supplied input. Its application image is an explicit earlier checkpoint. This task does not implement or deploy a new API.

Implement configure(model, *, host_port, volume_name) in starter/exercise.py. Return a deep independent copy. Preserve every field except API host publication and the pgdata volume reference. Keep labels and unknown settings unchanged. Never execute cleanup, create a volume, or mutate the supplied model.

Variant A uses integer host_port=18818. Set the API publication to 127.0.0.1:18818:8000. Variant B uses host_port=None. Remove the ports key so the API remains internal to the project network. A future proxy is outside this task. Removing publication alone does not provide load balancing or readiness routing.

For both variants set volumes.pgdata to an external volume named by volume_name. Accept only a cc08- prefix followed by one or more letters, digits, underscores or hyphens. This name declares the exercise's ownership convention. A prefix alone does not prove that an existing Docker resource is owned or safe to delete. Reject other names with ValueError.

A host port must be None or an integer from 1024 through 65535. Reject booleans, strings, fractional numbers and other values with ValueError. Keep internal API port 8000, postgres:5432, redis, non-root user, healthy dependency conditions and /ready probe unchanged. Deep copying includes nested labels, mounts, and environment settings.

From the repository root:

```bash
uv run --locked --group docker python courses/docker-for-ai-engineers/interview/changed-requirement/check.py --variant a --compose
```

Use --variant b for the internal-only case. Add --candidate with your file's path when working outside the starter. The untouched starter fails intentionally. --compose also asks the installed Compose CLI to validate a temporary configuration. It starts no services and deletes no Docker resources. It cannot establish live reachability, persistence or recovery. Reuse your actual Docker capstone observations for those critical checks and state their commit/environment.

Retain the original model, candidate diff, valid and invalid results, and a decision comparing loopback publication with internal-only routing. Read the [separate reviewer key](../mock/reviewer-key.md) after submission.
