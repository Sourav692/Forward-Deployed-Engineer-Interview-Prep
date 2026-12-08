# Docker command reference

Use the session's explicit resource names and selected variant. Examples below are command forms, not permission to remove unrelated resources. Inspect targeted fields rather than sharing full environment values.

| Command form | Purpose |
| --- | --- |
| `docker run --rm IMAGE COMMAND` | Disposable process; instance removed after exit |
| `docker run -it IMAGE sh` | Interactive process and shell inspection |
| `docker run -d -p 127.0.0.1:HOST:INTERNAL IMAGE` | Detached service with local host publication |
| `docker ps` / `docker ps -a` | Running instances / running plus stopped instances |
| `docker logs NAME` | stdout/stderr of that instance |
| `docker exec NAME COMMAND` | Additional command inside a running container |
| `docker inspect NAME` | Metadata, state and mounts; may expose environment values |
| `docker stop NAME` / `docker start NAME` | Stop/restart the same instance |
| `docker rm NAME` | Remove a stopped instance; the image remains |
| `docker build -f DOCKERFILE -t TAG CONTEXT` | Build with explicit recipe and context |
| `docker image ls` | List local images and tags |
| `docker volume create NAME` | Create named storage; use the documented ownership label with the lab helpers |
| `docker history TAG` / `docker image inspect TAG` | Layers/metadata and measured image bytes |
| `docker network create NAME` / `docker network inspect NAME` | Bridge and membership evidence |
| `docker volume inspect NAME` | Persistent storage metadata, not a backup check |
| `docker stats --no-stream NAME` | Snapshot of resource use, not a historical peak |
| `docker compose config --quiet` | Validate quietly; select the correct files/project first |
| `docker compose up -d --build` | Build and create/reconcile project instances |
| `docker compose ps -a` / `docker compose logs api` | Service state and logs |
| `docker compose exec api sh` | Inspect the running API |
| `docker compose run --rm --no-deps api python --version` | One-off command not requiring dependencies |
| `docker compose restart api` | Restart existing content/config; no rebuild |
| `docker compose down` | Remove project containers/network, preserve external database volume |

D04's base/selected files and project-directory prefix are in its [lab](sessions/04-compose-operations/lab/README.md). Its helper chooses those paths and ownership checks explicitly. External database volumes are not removed by ordinary shutdown. Manual deletion is a separate destructive reset. The optional future queue/worker topic from the original source is outside this four-session core.
