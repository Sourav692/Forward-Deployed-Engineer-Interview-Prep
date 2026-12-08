# Set up the Docker course

Use the [shared root setup](../crash-course-kit/README.md), Python 3.12, uv and a working Docker runtime with Compose. Run from the repository root:

```bash
uv sync --locked --group docker
uv run --locked --group docker crash-course doctor
uv run --locked --group docker crash-course setup-filter
docker version
docker compose version
```

Both Docker client and server must be reachable. The course was exercised on macOS arm64 with Docker Desktop/Linux arm64 containers. Linux and Windows/WSL host verification remains outstanding. The original source's broader platform suggestions are not claimed as tested here. Shell commands use POSIX syntax.

Use the root .venv interpreter for notebooks. Restart the kernel and run all cells after editing Python. Inspect the selected starter/reference path. Each lab has its own fixtures and checkpoint. D03 and D04 share a labelled external database volume, so stop the prior database before changing orchestration. The capstone uses a separate project and volume.

Allow disk space for images, cached builds and PostgreSQL data. Internet access is needed initially for packages/images. Theory HTML embeds its reader assets for offline study, but initial environment/image installation is not offline. Local service ports are described per lab. When occupied, inspect and choose an unused host mapping instead of stopping unrelated work.

All passwords and inputs supplied here are local demonstrations. Keep real secrets out of Git, image context, notebooks and shared inspection output. Normal cleanup removes labelled lab containers/networks and preserves database volumes. No broad prune belongs in the workflow.
