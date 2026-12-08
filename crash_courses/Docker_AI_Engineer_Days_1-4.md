---
title: Docker for AI Engineers — Days 1–4
subtitle: Hands-on Python, FastAPI, networking, persistence, and Docker Compose
---

# Docker for AI Engineers: Days 1–4

**A hands-on crash course using one evolving AI Document Assistant**  
**Audience:** Python / applied AI engineers  
**Pace:** 2–3 hours per day (approximately 11–12 hours total)  
**Environment:** macOS Terminal, Linux Bash, or Windows with Docker Desktop + WSL2  
**Approach:** 75–80% practical work; no external AI API key required

> **How to use this guide.** Complete the days in order. Code blocks marked with filenames contain the full intended contents. Run shell commands from the `ai-docker-lab` root unless told otherwise. Expected terminal outputs are representative, not exact version/ID/timestamp guarantees. Do not commit local `.env` files or reuse demonstration passwords in real services.

## Course outcomes

| Day | Focus | Final deliverable |
|---|---|---|
| 1 | Images, containers, Docker CLI, lifecycle, bind mounts | Python keyword-based assistant and minimal HTTP server, run from official Python image |
| 2 | FastAPI, Dockerfile, `.dockerignore`, build cache | Self-contained application image with HTTP endpoints |
| 3 | Bridge networking, Docker DNS, Redis, PostgreSQL, named volumes | Three interconnected containers with persistent history and cached answers |
| 4 | Compose YAML, healthchecks, service readiness, operations | Single-command three-service application using the Day 3 database volume |

## Project architecture by Day 4

```text
Client / curl / Swagger UI
          |
          | localhost:8000 (host-published)
          v
     FastAPI service  ------------------+
          |                            |
          | postgres:5432              | redis:6379
          v                            v
       PostgreSQL                    Redis
       query history                 answer cache (60s)
          |
          v
    Named volume: ai-day3-pgdata

Host ./data/knowledge.txt --read-only bind mount--> FastAPI /app/data
```

---

# Day 1 — Docker foundations

**Duration:** 150 minutes (30 theory, 120 hands-on)  
**Goal:** Run and inspect containers; execute Python without installing local dependencies; build the initial AI Document Assistant.

## 1. Essential theory

- **Image:** reusable packaged runtime and application template (e.g. `python:3.12-slim`).
- **Container:** an instance created from an image. It can be running, stopped, or removed.
- **Docker Engine:** creates, manages, and executes containers.
- **Registry:** hosts images, e.g. Docker Hub.
- **Dockerfile:** build instructions; we will write one on Day 2.
- **Bind mount:** exposes a host file/directory at a path inside the container.
- Containers generally share their Linux host's kernel; on macOS/Windows Docker Desktop commonly uses a Linux VM.

| Flag or command | Meaning |
|---|---|
| `docker run --rm` | Create/run a container and remove it after exit |
| `-it` | Interactive input and terminal |
| `-d` | Detached/background mode |
| `--name` | Assign an easy-to-reference container name |
| `-p 8080:80` | Publish container port 80 on host port 8080 |
| `docker ps` / `ps -a` | Running containers / all containers |
| `docker logs` | Container stdout/stderr |
| `docker exec` | Run a command inside a running container |
| `docker stop` / `start` / `rm` | Stop, restart, remove a container |

## 2. Lab A — Verify Docker (15 min)

Install Docker Desktop from <https://docs.docker.com/desktop/>. On Windows, enable its WSL2 backend.

```bash
docker --version
docker info
docker run --rm hello-world
```

**Expected:** a Docker version, engine information, and the hello-world success message. If you see `Cannot connect to the Docker daemon`, start Docker Desktop. If you see `docker: command not found`, check CLI installation and PATH.

## 3. Lab B — Execute Python in a container (15 min)

```bash
docker run --rm python:3.12-slim python -c "print('Hello from Python inside Docker')"
```

**Expected:** `Hello from Python inside Docker`.

```bash
docker run --rm -it python:3.12-slim python
```

Inside the REPL:

```python
import sys, platform
print(sys.version)
print(platform.system())  # Linux
exit()
```

Explore the isolated filesystem:

```bash
docker run --rm -it python:3.12-slim sh
# inside container:
pwd
ls
python --version
which python
exit
```

**Checkpoint:** explain why the container reports Linux even when your laptop runs macOS or Windows.

## 4. Lab C — Container lifecycle and HTTP port mapping (20 min)

```bash
docker run -d --name day1-nginx -p 127.0.0.1:8080:80 nginx:alpine
docker ps
docker logs day1-nginx
docker exec -it day1-nginx sh
# inside: ls /usr/share/nginx/html ; exit
```

Open <http://localhost:8080>: expect the Nginx welcome page.

```bash
docker stop day1-nginx
docker ps -a        # stopped container still exists
docker start day1-nginx
docker inspect day1-nginx
docker rm -f day1-nginx
```

**Checkpoint:** `stop` does not delete; removing the container does not delete its image.

## 5. Lab D — Write the Python AI Document Assistant (35 min)

Create the project:

```bash
mkdir -p ai-docker-lab/app ai-docker-lab/data
cd ai-docker-lab
touch app/__init__.py
```

**File: `data/knowledge.txt`**

```text
Docker containers package applications and their runtime dependencies.
A Docker image is a reusable template for creating containers.
Docker Compose defines and runs multi-container applications.
FastAPI is a Python framework for building HTTP APIs.
Redis can support caching and background job queues.
PostgreSQL is a relational database.
```

**File: `app/assistant.py`**

```python
import argparse
import re
from pathlib import Path


def load_document(path: str) -> list[str]:
    """Read a document with one fact on each nonempty line."""
    text = Path(path).read_text(encoding="utf-8")
    return [line.strip() for line in text.splitlines() if line.strip()]


def answer_question(question: str, facts: list[str]) -> str:
    """Return the fact with the greatest keyword overlap."""
    stop_words = {"what", "is", "are", "a", "the", "how", "does"}
    words = set(re.findall(r"\w+", question.lower())) - stop_words

    best_fact = None
    best_score = 0
    for fact in facts:
        fact_words = set(re.findall(r"\w+", fact.lower()))
        score = len(words & fact_words)
        if score > best_score:
            best_score = score
            best_fact = fact
    return best_fact or "No matching information found."


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--question", required=True)
    parser.add_argument("--document", default="data/knowledge.txt")
    args = parser.parse_args()
    facts = load_document(args.document)
    print(f"Question: {args.question}")
    print(f"Answer: {answer_question(args.question, facts)}")


if __name__ == "__main__":
    main()
```

Run it from the project root *without installing Python packages on the host*:

```bash
docker run --rm \
  --mount type=bind,source="$(pwd)",target=/workspace,readonly \
  -w /workspace \
  python:3.12-slim \
  python -m app.assistant --question "What is Docker Compose?"
```

**Expected:**

```text
Question: What is Docker Compose?
Answer: Docker Compose defines and runs multi-container applications.
```

Try `--question "What is Redis?"`: expected `Redis can support caching and background job queues.` Add another line to the host knowledge file and repeat the command. It appears immediately because the directory is bind-mounted, not copied into an image.

## 6. Lab E — Serve the assistant over HTTP (20 min)

**File: `app/server.py` (Day 1 only; replaced by FastAPI on Day 2)**

```python
import json
from http.server import BaseHTTPRequestHandler, HTTPServer
from app.assistant import answer_question, load_document


class AssistantHandler(BaseHTTPRequestHandler):
    def send_json(self, status, payload):
        body = json.dumps(payload).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        if self.path == "/health":
            self.send_json(200, {"status": "healthy"})
        else:
            self.send_json(404, {"error": "Not found"})

    def do_POST(self):
        if self.path != "/ask":
            self.send_json(404, {"error": "Not found"})
            return
        try:
            length = int(self.headers.get("Content-Length", "0"))
            if not (0 < length <= 4096):
                self.send_json(400, {"error": "Invalid request size"})
                return
            data = json.loads(self.rfile.read(length).decode("utf-8"))
            question = data.get("question")
            if not isinstance(question, str) or not question.strip():
                self.send_json(400, {"error": "Question is required"})
                return
            facts = load_document("data/knowledge.txt")
            self.send_json(200, {
                "question": question,
                "answer": answer_question(question, facts),
            })
        except (ValueError, UnicodeDecodeError):
            self.send_json(400, {"error": "Invalid JSON"})
        except OSError:
            self.send_json(500, {"error": "Document unavailable"})


if __name__ == "__main__":
    server = HTTPServer(("0.0.0.0", 8000), AssistantHandler)
    print("Assistant running on port 8000", flush=True)
    server.serve_forever()
```

Run and test:

```bash
docker run -d --name ai-assistant-day1 \
  -p 127.0.0.1:8000:8000 \
  --mount type=bind,source="$(pwd)",target=/workspace,readonly \
  -w /workspace python:3.12-slim python -m app.server

docker ps
docker logs ai-assistant-day1
curl -i http://localhost:8000/health
curl -X POST http://localhost:8000/ask \
  -H 'Content-Type: application/json' \
  -d '{"question":"What is Docker Compose?"}'
```

**Expected response body:**

```json
{"question":"What is Docker Compose?","answer":"Docker Compose defines and runs multi-container applications."}
```

Experiment with `docker stop ai-assistant-day1` (request fails), `docker start ai-assistant-day1` (request succeeds), then `docker rm -f ai-assistant-day1`.

## 7. Day 1 debugging exercises and solutions (30 min)

| Failure to reproduce | Diagnostic | Solution |
|---|---|---|
| `docker run --name day1-exit python:3.12-slim python -c "print('Done')"` disappears from `docker ps` | `docker ps -a`, `docker logs day1-exit` | Command exited normally; container is stopped. Remove with `docker rm day1-exit`. |
| Host port 8000 already allocated | `docker ps` and host listener check | Stop existing listener or use `-p 127.0.0.1:9000:8000`. |
| `python /workspace/app/assistant.py` says file missing | Inspect image and mounts | Add the `--mount` and working directory; base Python image does not include local source. |
| HTTP server runs but browser cannot reach it | Inspect `docker ps` port mapping | Publish port with `-p` and bind server to `0.0.0.0` inside container. |
| Reusing a stopped container name fails | `docker ps -a` | `docker start NAME`, `docker rm NAME`, or use a different name. |

## 8. Day 1 completion criteria (15 min)

- [ ] Run a Python program with `docker run --rm`.
- [ ] Explain image vs container vs engine.
- [ ] Expose an HTTP service on a host port.
- [ ] Use `ps`, `ps -a`, `logs`, `exec`, `inspect`, `stop`, `start`, `rm`.
- [ ] Run `assistant.py` through a bind mount.
- [ ] Explain why stopping the Python server makes `/health` unavailable.

**Day 1 exit challenge:** Start the assistant on host port 9000, call `/ask`, inspect logs, stop and restart it without deleting the source files.

---

# Day 2 — Dockerizing the Python FastAPI app

**Duration:** 180 minutes (35 theory, 145 hands-on)  
**Goal:** Replace the minimal HTTP server with FastAPI and build a self-contained application image.

## 1. Theory: Dockerfile and build cache (20 min)

| Instruction | Meaning |
|---|---|
| `FROM` | Choose base image |
| `WORKDIR` | Default directory for subsequent steps and startup |
| `COPY` | Package files into image at build time |
| `RUN` | Execute command at image build time |
| `ENV` | Set environment variable |
| `EXPOSE` | Document listening port; does **not** publish it |
| `CMD` | Default command on container startup |
| `ENTRYPOINT` | Executable that receives command arguments |

**Why copy dependencies first?** Docker caches build steps. Placing `COPY requirements.txt` and `RUN pip install` before `COPY app/` lets Docker often reuse the installed packages if only source code changes. `pip --no-cache-dir` is distinct from Docker layer caching.

## 2. Lab A — FastAPI implementation (40 min)

Keep `app/assistant.py`, `app/__init__.py`, and `data/knowledge.txt`. Keep `app/server.py` only for reference.

**File: `requirements.txt`**

```text
fastapi>=0.115,<1.0
uvicorn>=0.30,<1.0
```

**File: `app/main.py` (Day 2 version)**

```python
from pathlib import Path
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
from app.assistant import load_document, answer_question

app = FastAPI(title="AI Document Assistant", version="0.2.0")
PROJECT_ROOT = Path(__file__).resolve().parent.parent
DOCUMENT_PATH = PROJECT_ROOT / "data" / "knowledge.txt"


class QuestionRequest(BaseModel):
    question: str = Field(min_length=1, max_length=1000)


def get_facts() -> list[str]:
    try:
        return load_document(str(DOCUMENT_PATH))
    except OSError as exc:
        raise HTTPException(503, "Knowledge document is unavailable") from exc


@app.get("/health")
def health():
    return {"status": "healthy", "version": "0.2.0"}


@app.get("/documents")
def list_documents():
    facts = get_facts()
    return {"total": len(facts), "facts": facts}


@app.post("/ask")
def ask(request: QuestionRequest):
    facts = get_facts()
    return {
        "question": request.question,
        "answer": answer_question(request.question, facts),
        "source": "knowledge.txt",
    }
```

Temporary development run using the official Python image:

```bash
docker run --rm -it --name ai-day2-dev \
  -p 127.0.0.1:8000:8000 \
  --mount type=bind,source="$(pwd)",target=/workspace \
  -w /workspace python:3.12-slim \
  sh -c 'pip install -r requirements.txt && python -m uvicorn app.main:app --host 0.0.0.0 --port 8000'
```

Visit <http://localhost:8000/docs>. In a second terminal:

```bash
curl http://localhost:8000/health
curl http://localhost:8000/documents
curl -X POST http://localhost:8000/ask \
  -H 'Content-Type: application/json' \
  -d '{"question":"What is Docker Compose?"}'
```

**Expected health:** `{"status":"healthy","version":"0.2.0"}`. The `/ask` response includes the matching fact and `source: knowledge.txt`. Stop the temporary server with Ctrl+C.

## 3. Lab B — Write the Dockerfile (30 min)

**File: `Dockerfile`**

```dockerfile
FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY app/ ./app/
COPY data/ ./data/
EXPOSE 8000
CMD ["python", "-m", "uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
```

**File: `.dockerignore`**

```text
__pycache__/
*.pyc
*.pyo
.venv/
venv/
.pytest_cache/
.mypy_cache/
.git/
.env
.env.*
!.env.example
*.pem
*.key
secrets/
.vscode/
.idea/
.DS_Store
*.log
dist/
build/
app/server.py
```

**File: `.gitignore`**

```text
__pycache__/
*.pyc
.venv/
venv/
.pytest_cache/
.env
.env.*
!.env.example
*.log
.DS_Store
```

`.dockerignore` controls build context; `.gitignore` controls normally untracked files in Git. Neither retroactively removes secrets from earlier images or commits. `EXPOSE` does not expose a port to the laptop; `-p` does. The Uvicorn server must listen on `0.0.0.0` inside the container.

## 4. Lab C — Build, run, and inspect image (25 min)

```bash
docker build -t ai-document-assistant:day2 .
docker image ls ai-document-assistant
docker run -d --name ai-assistant-day2 \
  -p 127.0.0.1:8000:8000 ai-document-assistant:day2
curl http://localhost:8000/health
curl -X POST http://localhost:8000/ask \
  -H 'Content-Type: application/json' \
  -d '{"question":"What is Redis?"}'
```

**Expected:** version 0.2.0 and the answer `Redis can support caching and background job queues.`

Inspect the packaged source:

```bash
docker logs ai-assistant-day2
docker exec -it ai-assistant-day2 sh
# inside:
pwd                     # /app
ls app/ data/
python -m pip show fastapi
exit
```

Launch a second independent container from the **same image**:

```bash
docker run -d --name ai-assistant-copy \
  -p 127.0.0.1:8001:8000 ai-document-assistant:day2
curl http://localhost:8001/health
```

**Checkpoint:** image packages code and dependencies; each container is a separate runtime instance.

## 5. Lab D — Cache invalidation experiment (20 min)

```bash
# Rebuild unchanged, inspect CACHED lines
docker build --progress=plain -t ai-document-assistant:day2 .
```

Change the `version` and `/health` response in `app/main.py` to `0.2.1`, then:

```bash
docker build --progress=plain -t ai-document-assistant:day2-v2 .
curl http://localhost:8000/health    # old container still says 0.2.0
docker rm -f ai-assistant-day2
docker run -d --name ai-assistant-day2 \
  -p 127.0.0.1:8000:8000 ai-document-assistant:day2-v2
curl http://localhost:8000/health    # now 0.2.1
```

The dependency-install step should usually be cached when `requirements.txt` is unchanged. Add `httpx>=0.27,<1.0` temporarily to `requirements.txt`, rebuild, and observe the dependency step re-run. Remove the temporary dependency afterward.

```bash
docker history ai-document-assistant:day2-v2
docker image inspect ai-document-assistant:day2-v2
```

## 6. Day 2 debugging challenges and solutions (30 min)

| Challenge | Cause and fix |
|---|---|
| `CMD ["python", "app/main.py"]` yields `ModuleNotFoundError` | Running as a file may not add the project root to module search path. Use `python -m uvicorn app.main:app ...` in `/app`. |
| Host port 8000 is allocated | Another container/process owns it. Use port 8002 or remove the old instance. |
| `/health` succeeds but `/ask` returns 503 | Knowledge file was not copied. Verify `COPY data/ ./data/` and the file inside image. |
| Uvicorn bound to `127.0.0.1` inside the container | Listen on `0.0.0.0`; publish a host port separately. |
| Editing `main.py` doesn't change running service | Rebuild the image and recreate container; image files are not a live bind mount. |
| Building from inside `app/` cannot find `requirements.txt` | Build context is wrong. Run `docker build ... .` from the project root. |

For a failed startup, inspect logs and run a shell directly from the image:

```bash
docker ps -a
docker logs ai-assistant-day2
docker run --rm -it --entrypoint sh ai-document-assistant:day2-v2
```

## 7. Day 2 completion assessment (15 min)

```bash
docker build -t ai-document-assistant:final-day2 .
docker run -d --name assistant-one -p 127.0.0.1:9000:8000 ai-document-assistant:final-day2
docker run -d --name assistant-two -p 127.0.0.1:9001:8000 ai-document-assistant:final-day2
curl http://localhost:9000/health
curl http://localhost:9001/documents
curl -X POST http://localhost:9000/ask \
  -H 'Content-Type: application/json' -d '{"question":"What is PostgreSQL?"}'
docker exec assistant-one ls /app/data
docker exec assistant-one python -m pip show fastapi
```

**Expected answer:** `PostgreSQL is a relational database.`

- [ ] I can package code and libraries in an image.
- [ ] I can explain `RUN` vs `CMD` and image build caching.
- [ ] I can use `.dockerignore`.
- [ ] I can create two containers from one image.
- [ ] I can debug a failed build or incorrect startup command.

Cleanup without deleting images:

```bash
docker rm -f ai-assistant-day2 ai-assistant-copy assistant-one assistant-two
```

---

# Day 3 — Docker networking, Redis, PostgreSQL, and persistence

**Duration:** 180 minutes (35 theory, 145 hands-on)  
**Goal:** Connect independently running containers over Docker DNS; persist question history and cache answers.

## 1. Theory: networking and storage

On a user-defined Docker bridge network, containers can resolve one another by name. `localhost` inside the FastAPI container refers to **FastAPI's own container**, not the PostgreSQL container.

| Use case | Recommended connection hostname |
|---|---|
| Host to published database | `localhost` (when port explicitly published) |
| FastAPI to database on custom network | `day3-postgres` |
| FastAPI to cache on custom network | `day3-redis` |

**Bind mount:** host-backed directory, useful for source code and editable knowledge files. **Named volume:** Docker-managed persistent storage, useful for PostgreSQL. Removing a container does not by itself remove a named volume. A volume is not a backup.

## 2. Lab A — Create and inspect a network (20 min)

```bash
docker network ls
docker network create ai-day3-net
docker network inspect ai-day3-net

docker run -d --name day3-dns-demo --network ai-day3-net nginx:alpine
docker run --rm --network ai-day3-net busybox:1.36 nslookup day3-dns-demo
docker run --rm --network ai-day3-net busybox:1.36 wget -qO- http://day3-dns-demo
docker rm -f day3-dns-demo
```

**Expected:** DNS returns a container IP (varies) and HTTP returns Nginx HTML, without any published Nginx port.

## 3. Lab B — Start database and cache (25 min)

```bash
docker volume create ai-day3-pgdata
docker volume inspect ai-day3-pgdata
```

**File: `.env.day3.db`**

```ini
POSTGRES_USER=aiuser
POSTGRES_PASSWORD=local-only-demo-password
POSTGRES_DB=aidb
```

```bash
docker run -d --name day3-postgres \
  --network ai-day3-net --env-file .env.day3.db \
  --mount type=volume,source=ai-day3-pgdata,target=/var/lib/postgresql/data \
  postgres:17

docker logs day3-postgres
docker exec day3-postgres pg_isready -U aiuser -d aidb
docker exec -it day3-postgres psql -U aiuser -d aidb
```

At the `psql` prompt, run `SELECT current_database(), current_user;` (expect `aidb` and `aiuser`) and exit with `\q`.

```bash
docker run -d --name day3-redis --network ai-day3-net redis:7-alpine
docker exec day3-redis redis-cli PING        # PONG
docker exec day3-redis redis-cli SET framework Docker
docker exec day3-redis redis-cli GET framework
```

Don't publish database or Redis ports to the laptop; FastAPI reaches them on the internal network. This guide uses `postgres:17` and its data directory `/var/lib/postgresql/data`; PostgreSQL 18+ image layout differs.

## 4. Lab C — Add Python persistence and caching (40 min)

**File: `requirements.txt` (replace Day 2 contents)**

```text
fastapi>=0.115,<1.0
uvicorn>=0.30,<1.0
psycopg[binary]>=3.2,<4.0
redis>=5.0,<7.0
```

**File: `app/database.py`**

```python
import os
import psycopg
from psycopg.rows import dict_row


def get_connection():
    return psycopg.connect(os.environ["DATABASE_URL"])


def initialize_database():
    with get_connection() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS question_history (
                id BIGSERIAL PRIMARY KEY,
                question TEXT NOT NULL,
                answer TEXT NOT NULL,
                cache_hit BOOLEAN NOT NULL,
                created_at TIMESTAMPTZ DEFAULT NOW()
            )
        """)


def save_question(question, answer, cache_hit):
    with get_connection() as conn:
        conn.execute(
            """INSERT INTO question_history (question, answer, cache_hit)
               VALUES (%s, %s, %s)""",
            (question, answer, cache_hit),
        )


def get_history():
    with get_connection() as conn:
        with conn.cursor(row_factory=dict_row) as cursor:
            cursor.execute("""
                SELECT id, question, answer, cache_hit, created_at
                FROM question_history ORDER BY id DESC LIMIT 20
            """)
            return cursor.fetchall()
```

**File: `app/main.py` (replace Day 2 contents; retain throughout Day 4)**

```python
import hashlib
import os
import time
from contextlib import asynccontextmanager
from pathlib import Path

import psycopg
import redis
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

from app.assistant import answer_question, load_document
from app.database import get_history, initialize_database, save_question, get_connection

PROJECT_ROOT = Path(__file__).resolve().parent.parent
DOCUMENT_PATH = PROJECT_ROOT / "data" / "knowledge.txt"
REDIS_URL = os.environ["REDIS_URL"]
CACHE_TTL_SECONDS = 60
cache = redis.Redis.from_url(REDIS_URL, decode_responses=True)


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Day 3/4 teaching implementation: simple retry on database startup.
    for attempt in range(20):
        try:
            initialize_database()
            print("Database initialized", flush=True)
            break
        except psycopg.OperationalError:
            if attempt == 19:
                raise
            print("Waiting for PostgreSQL...", flush=True)
            time.sleep(1)
    yield


app = FastAPI(title="AI Document Assistant", version="0.3.0", lifespan=lifespan)


class QuestionRequest(BaseModel):
    question: str = Field(min_length=1, max_length=1000)


@app.get("/health")
def health():
    return {"status": "healthy", "version": "0.3.0"}


@app.get("/ready")
def ready():
    try:
        with get_connection() as conn:
            conn.execute("SELECT 1")
        cache.ping()
        return {"status": "ready"}
    except (psycopg.Error, redis.RedisError) as exc:
        raise HTTPException(503, "Dependency unavailable") from exc


@app.get("/documents")
def documents():
    try:
        facts = load_document(str(DOCUMENT_PATH))
    except OSError as exc:
        raise HTTPException(503, "Knowledge document unavailable") from exc
    return {"total": len(facts), "facts": facts}


@app.post("/ask")
def ask(request: QuestionRequest):
    question = request.question
    normalized = question.strip().lower()
    cache_key = "answer:" + hashlib.sha256(normalized.encode("utf-8")).hexdigest()
    try:
        answer = cache.get(cache_key)
        cache_hit = answer is not None
        if not cache_hit:
            facts = load_document(str(DOCUMENT_PATH))
            answer = answer_question(question, facts)
            cache.setex(cache_key, CACHE_TTL_SECONDS, answer)
        save_question(question, answer, cache_hit)
        return {
            "question": question,
            "answer": answer,
            "cache_hit": cache_hit,
            "source": "knowledge.txt",
        }
    except OSError as exc:
        raise HTTPException(503, "Knowledge document unavailable") from exc
    except (psycopg.Error, redis.RedisError) as exc:
        raise HTTPException(503, "Database or cache unavailable") from exc


@app.get("/history")
def history():
    try:
        return {"items": get_history()}
    except psycopg.Error as exc:
        raise HTTPException(503, "Database unavailable") from exc
```

**Engineering note:** This intentionally small learning implementation uses synchronous startup waits and a new PostgreSQL connection per operation. Production systems should add a connection pool, bounded timeouts, schema migrations, cache failure fallback, and cache invalidation based on document versions.

**File: `.env.day3.api`**

```ini
DATABASE_URL=postgresql://aiuser:local-only-demo-password@day3-postgres:5432/aidb
REDIS_URL=redis://day3-redis:6379/0
PYTHONUNBUFFERED=1
```

The database and Redis hostnames are container names on `ai-day3-net`, not `localhost`.

## 5. Lab D — Build and connect FastAPI (20 min)

Keep the Day 2 Dockerfile; it already copies `requirements.txt`, `app/`, and `data/`.

```bash
docker build -t ai-document-assistant:day3 .
docker run -d --name ai-assistant-day3 --network ai-day3-net \
  --env-file .env.day3.api -p 127.0.0.1:8000:8000 \
  --mount type=bind,source="$(pwd)/data",target=/app/data,readonly \
  ai-document-assistant:day3

docker logs ai-assistant-day3
curl http://localhost:8000/health
curl http://localhost:8000/ready
```

**Expected:** `/health` returns `{"status":"healthy","version":"0.3.0"}` and `/ready` returns `{"status":"ready"}`.

Test Redis cache and PostgreSQL history:

```bash
curl -X POST http://localhost:8000/ask \
  -H 'Content-Type: application/json' \
  -d '{"question":"What is Docker Compose?"}'
# Repeat within 60 seconds: cache_hit should change false -> true.
curl http://localhost:8000/history

docker exec day3-postgres psql -U aiuser -d aidb \
  -c 'SELECT id, question, cache_hit FROM question_history ORDER BY id DESC LIMIT 10;'

docker exec day3-redis redis-cli --scan --pattern 'answer:*'
```

**Expected:** history rows in PostgreSQL; Redis hashed cache keys; first cold query `cache_hit: false`, next query within 60s `cache_hit: true`.

## 6. Lab E — Persistence and bind mount experiments (20 min)

**Persistent database experiment:**

```bash
docker exec day3-postgres psql -U aiuser -d aidb \
  -c 'SELECT COUNT(*) FROM question_history;'
docker rm -f day3-postgres
# Named volume remains:
docker volume inspect ai-day3-pgdata
# Recreate with the same volume:
docker run -d --name day3-postgres --network ai-day3-net \
  --env-file .env.day3.db \
  --mount type=volume,source=ai-day3-pgdata,target=/var/lib/postgresql/data \
  postgres:17
# Wait for readiness, then check the count:
docker exec day3-postgres pg_isready -U aiuser -d aidb
docker exec day3-postgres psql -U aiuser -d aidb \
  -c 'SELECT COUNT(*) FROM question_history;'
```

**Expected:** previously committed rows survive PostgreSQL container removal/recreation.

**Live document experiment:** Append to `data/knowledge.txt`:

```text
Vector databases store embeddings for similarity search.
```

Then ask `What are vector databases?` via `/ask` without rebuilding. Expected: that new line is returned. Existing questions might have stale cached answers for up to 60 seconds; editing a bind-mounted document does not automatically invalidate Redis.

**TTL experiment:**

```bash
docker exec day3-redis redis-cli --scan --pattern 'answer:*'
# Insert one returned key below:
docker exec day3-redis redis-cli TTL '<cache-key>'
```

**Expected:** positive seconds remaining (at most 60), or `-2` after expiration.

## 7. Day 3 debugging challenges and solutions (35 min)

| Reproduced symptom | Diagnosis and fix |
|---|---|
| FastAPI tries `localhost:5432` | Wrong network namespace: use `day3-postgres:5432`. |
| `redis-server` DNS name not found | Container name is `day3-redis`; verify `docker network inspect ai-day3-net`. |
| Database accepts TCP but rejects password | Wrong credentials; the values used at first volume initialization remain effective until changed via SQL. |
| `/health` 200 but `/ready` 503 when Redis stopped | Liveness and readiness differ; restart Redis and verify `/ready`. |
| Changing `POSTGRES_DB` in environment doesn't recreate DB | Init variables only apply to an empty data directory; use SQL/migrations or a separate fresh volume. |
| Image contains old file but running container sees newer data | Bind mount overlays image's `/app/data`; rebuild image if you want the new document packaged. |

Useful diagnostics:

```bash
docker ps -a
docker logs ai-assistant-day3
docker logs day3-postgres
docker network inspect ai-day3-net
docker exec day3-postgres pg_isready -U aiuser -d aidb
docker exec day3-redis redis-cli PING
```

**Do not paste complete `docker inspect` output publicly:** environment variables can include credentials.

## 8. Day 3 completion and cleanup

- [ ] Both `day3-postgres` and `day3-redis` resolve from the API container.
- [ ] First repeated question is a cache miss and the next is a hit.
- [ ] Question history exists in PostgreSQL.
- [ ] Removing/recreating PostgreSQL preserves rows.
- [ ] Editing bind-mounted data changes visible document facts without image rebuild.
- [ ] Explain host vs container `localhost`, named volumes vs bind mounts, and `/health` vs `/ready`.

Remove containers and network **but preserve the PostgreSQL volume**:

```bash
docker rm -f ai-assistant-day3 day3-postgres day3-redis
docker network rm ai-day3-net
docker volume ls        # ai-day3-pgdata should remain
```

---

# Day 4 — Docker Compose, healthchecks, and operating the stack

**Duration:** 180 minutes (30 theory, 150 hands-on)  
**Goal:** Replace manual container orchestration with declarative Compose; reuse the same Day 3 data.

## 1. Compose fundamentals (20 min)

Compose describes multiple services in YAML. It creates a project-scoped network (usually `ai-docker-lab_default`) and lets services resolve each other using their service names.

| Compose field | Meaning |
|---|---|
| `services` | Define each application component |
| `build` / `image` | Build an image / choose its tag |
| `ports` | Publish host-facing ports |
| `env_file` | Inject environment variables into the service |
| `volumes` | Bind-mounted or named persistent storage |
| `depends_on` | Manage service startup ordering |
| `condition: service_healthy` | Wait for a dependency's configured healthcheck |
| `healthcheck` | Verify an application's configured health command |
| `restart` | Configure eligible restart behavior |
| `external: true` volume | Use a volume managed outside the Compose project |

Short-form `depends_on` does not guarantee dependency readiness; long-form `service_healthy` waits for healthcheck success **during startup**, but does not guarantee continuous recovery after future failures. Application-level timeouts and retries remain useful.

```bash
docker compose version
```

## 2. Lab A — Prepare Compose environment files (35 min including YAML)

**Keep these existing files unchanged:** `app/assistant.py`, Day 3 `app/database.py`, Day 3 `app/main.py`, `requirements.txt`, `Dockerfile`, `data/knowledge.txt`.

Verify the named volume (do **not** remove it):

```bash
docker volume inspect ai-day3-pgdata
# Only if it does not exist:
# docker volume create ai-day3-pgdata
```

If still running, remove old Day 3 containers (not their volume):

```bash
docker rm -f ai-assistant-day3 day3-postgres day3-redis
```

**File: `.env.day4.db`**

```ini
POSTGRES_USER=aiuser
POSTGRES_PASSWORD=local-only-demo-password
POSTGRES_DB=aidb
```

**File: `.env.day4.api`**

```ini
DATABASE_URL=postgresql://aiuser:local-only-demo-password@postgres:5432/aidb
REDIS_URL=redis://redis:6379/0
PYTHONUNBUFFERED=1
```

Notice the DNS hostname change from `day3-postgres` / `day3-redis` to the Compose service names `postgres` / `redis`. These are internal ports; only the API gets a host port. Preserve the original database password if reusing an initialized volume.

## 3. The complete `compose.yaml`

**File: `compose.yaml`**

```yaml
name: ai-docker-lab

services:
  api:
    build:
      context: .
      dockerfile: Dockerfile
    image: ai-document-assistant:day4
    ports:
      - "127.0.0.1:8000:8000"
    env_file:
      - .env.day4.api
    volumes:
      - ./data:/app/data:ro
    depends_on:
      postgres:
        condition: service_healthy
      redis:
        condition: service_healthy
    healthcheck:
      test:
        - CMD
        - python
        - -c
        - "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8000/ready', timeout=3)"
      interval: 10s
      timeout: 5s
      retries: 5
      start_period: 15s
    restart: unless-stopped

  postgres:
    image: postgres:17
    env_file:
      - .env.day4.db
    volumes:
      - pgdata:/var/lib/postgresql/data
    healthcheck:
      test:
        - CMD-SHELL
        - 'pg_isready -U "$$POSTGRES_USER" -d "$$POSTGRES_DB"'
      interval: 5s
      timeout: 3s
      retries: 10
      start_period: 15s
    restart: unless-stopped

  redis:
    image: redis:7-alpine
    healthcheck:
      test: ["CMD", "redis-cli", "ping"]
      interval: 5s
      timeout: 3s
      retries: 5
      start_period: 5s
    restart: unless-stopped

volumes:
  pgdata:
    external: true
    name: ai-day3-pgdata
```

**Design decisions:**

1. No `ports` on PostgreSQL/Redis: internal-only access.
2. API publishes only to host loopback (`127.0.0.1`).
3. Database volume is external and reused; Compose will not manage its deletion.
4. Redis cache is intentionally ephemeral; it may be lost when recreated.
5. API readiness uses `/ready`, which checks PostgreSQL and Redis, while `/health` checks basic HTTP liveness.
6. `$$POSTGRES_USER` / `$$POSTGRES_DB` defer substitution to the PostgreSQL container's shell instead of Compose's host-side interpolation.
7. File-level `.env` for Compose interpolation is **not** the same as a service-level `env_file:`; this project uses the latter.
8. This is a local-development configuration, not a production secret-management solution.

Validate:

```bash
docker compose config --quiet
docker compose config --services
# Expected three services: api, postgres, redis
```

Warning: `docker compose config` without `--quiet` may print environment values, including secrets.

## 4. Lab B — Start and verify the stack (25 min)

```bash
docker compose up -d --build
docker compose ps -a
docker compose logs api
docker compose logs postgres
docker compose logs redis
```

**Expected:** all three containers eventually show `healthy`; API logs include `Database initialized` and Uvicorn startup.

```bash
curl http://localhost:8000/health
# {"status":"healthy","version":"0.3.0"}
curl http://localhost:8000/ready
# {"status":"ready"}
curl -X POST http://localhost:8000/ask \
  -H 'Content-Type: application/json' \
  -d '{"question":"What is Docker Compose?"}'
curl http://localhost:8000/history
```

Run the `/ask` command twice within 60 seconds: expected cache miss and then cache hit. If Redis already has an entry, use a new question to force an initial miss. Open Swagger at <http://localhost:8000/docs>.

## 5. Lab C — Verify DNS and persistence (20 min)

Service discovery from API:

```bash
docker compose exec api python -c "import socket; print(socket.gethostbyname('postgres'))"
docker compose exec api python -c "import socket; print(socket.gethostbyname('redis'))"
```

**Expected:** internal container addresses that vary by Docker host.

Inspect database state:

```bash
docker compose exec postgres psql -U aiuser -d aidb \
  -c 'SELECT id, question, cache_hit FROM question_history ORDER BY id DESC LIMIT 5;'
docker compose exec postgres psql -U aiuser -d aidb \
  -c 'SELECT COUNT(*) FROM question_history;'
```

Stop, remove, and recreate the stack:

```bash
docker compose down
docker compose up -d
docker compose exec postgres psql -U aiuser -d aidb \
  -c 'SELECT COUNT(*) FROM question_history;'
```

**Expected:** the same stored history rows remain. Redis data need not survive recreation. Editing `data/knowledge.txt` on your laptop is reflected immediately in `/documents` because of the bind mount; previously cached `/ask` answers may remain stale until TTL expiration.

## 6. Lab D — Day-to-day operations (20 min)

```bash
# Rebuild just the API (dependency services remain available)
docker compose up -d --build api

# Or explicitly build then recreate only the API
docker compose build api
docker compose up -d --no-deps api

# Restart without rebuilding
docker compose restart api

# Inspect running services
docker compose ps
docker compose logs -f api

# Execute in an existing container
docker compose exec api sh

# Run a one-off command using the API image
docker compose run --rm --no-deps api python --version

docker compose run --rm --no-deps api \
  python -m app.assistant --question 'What is Redis?'

# Inspect Redis
docker compose exec redis redis-cli PING
```

**Important distinction:** `restart` restarts existing containers; it does not rebuild an image or apply environment-file changes. Changing image contents requires build + recreate. Changing environment-file values requires recreation.

**Scaling thought experiment:** `docker compose up -d --scale api=2` conflicts with the fixed host port `8000`. For multiple API replicas, use internal networking behind a reverse proxy/load balancer; do not map every replica to the same host port.

## 7. Lab E — Python end-to-end smoke test

**File: `tests/smoke_day4.py`**

```python
import json
import urllib.request
from urllib.error import HTTPError, URLError

BASE_URL = "http://localhost:8000"


def get_json(path):
    with urllib.request.urlopen(BASE_URL + path, timeout=5) as response:
        return json.load(response)


def post_question(question):
    payload = json.dumps({"question": question}).encode("utf-8")
    request = urllib.request.Request(
        BASE_URL + "/ask",
        data=payload,
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    with urllib.request.urlopen(request, timeout=5) as response:
        return json.load(response)


def main():
    assert get_json("/health")["status"] == "healthy"
    print("PASS: API health")
    assert get_json("/ready")["status"] == "ready"
    print("PASS: PostgreSQL and Redis")
    assert get_json("/documents")["total"] > 0
    print("PASS: Knowledge document")

    question = "What is Docker Compose?"
    first = post_question(question)
    second = post_question(question)
    assert "Docker Compose" in first["answer"]
    assert first["answer"] == second["answer"]
    assert second["cache_hit"] is True
    print("PASS: Retrieval and Redis cache")

    assert len(get_json("/history")["items"]) >= 2
    print("PASS: PostgreSQL history")
    print("ALL SMOKE TESTS PASSED")


if __name__ == "__main__":
    try:
        main()
    except (AssertionError, HTTPError, URLError) as error:
        print(f"SMOKE TEST FAILED: {error}")
        raise
```

Run from the **host**, where Python 3 is installed:

```bash
python3 tests/smoke_day4.py
```

**Expected:** five `PASS` lines and `ALL SMOKE TESTS PASSED`. On Windows use `python` if `python3` is unavailable. The smoke test itself doesn't need FastAPI installed on the host; it uses Python standard library.

## 8. Day 4 debugging challenges and solutions (40 min)

| Challenge / reproduction | Root cause / solution |
|---|---|
| Change `depends_on` to `service_started` and recreate stack | A started process might not yet be ready; use `service_healthy` and still handle runtime failures. |
| Use `day3-postgres` as Compose DB hostname | Compose DNS name is `postgres`; restore it in `.env.day4.api`, then `docker compose up -d --force-recreate api`. |
| Change external volume name to nonexistent volume | `external: true` requires the volume to exist; restore `ai-day3-pgdata` or create a separate lab volume. |
| Change API healthcheck path to `/missing` | HTTP 404 makes healthcheck fail; restore `/ready` and recreate API. |
| Change `POSTGRES_PASSWORD` with existing DB volume | Init env vars do not rotate credentials for existing clusters; restore password or change database role via SQL. |
| Modify `main.py` then only `docker compose restart api` | Image still contains old code; `docker compose up -d --build api`. |
| `docker compose up -d --scale api=2` | Fixed host port 8000 conflicts; use reverse proxy/load balancer design. |
| `docker compose stop redis` yields `/health` 200 but `/ready` 503 | Liveness and dependency readiness differ; `docker compose start redis`. |

Healthcheck inspection:

```bash
docker inspect --format '{{json .State.Health}}' "$(docker compose ps -q api)"
docker inspect --format '{{.State.Health.Status}}' "$(docker compose ps -q api)"
```

Expected status when working: `healthy`. Restore any deliberate file edits before resuming the course.

## 9. Day 4 final assessment and cleanup (20 min)

```bash
docker compose config --quiet
docker compose up -d --build
docker compose ps
python3 tests/smoke_day4.py

docker compose exec postgres psql -U aiuser -d aidb \
  -c 'SELECT COUNT(*) FROM question_history;'

docker compose down
docker compose up -d
docker compose exec postgres psql -U aiuser -d aidb \
  -c 'SELECT COUNT(*) FROM question_history;'
```

- [ ] I can explain Compose services, networks, `env_file`, volumes, healthchecks, and `depends_on`.
- [ ] I can start the complete stack using `docker compose up -d --build`.
- [ ] API, PostgreSQL, and Redis become healthy.
- [ ] I can call `/ask` and inspect history.
- [ ] I can reuse the original Day 3 named volume.
- [ ] I can update application source by rebuilding only the API.
- [ ] I can diagnose at least four Compose failures.
- [ ] The Python smoke test passes.

Final stop (preserve the external database volume for Day 5):

```bash
docker compose down
docker volume ls           # ai-day3-pgdata still exists
```

**Avoid** `docker system prune -a --volumes` and don't remove `ai-day3-pgdata` if you wish to preserve history. The external volume is also not removed by ordinary `docker compose down -v` under this Compose definition, but deleting it manually would destroy the lab's persistent data.

---

# Consolidated command memory card

| Command | What it does |
|---|---|
| `docker run --rm IMAGE ...` | One-off container |
| `docker run -d -p HOST:CONTAINER IMAGE` | Detached service with published port |
| `docker ps -a` | Running and stopped containers |
| `docker logs NAME` | App logs |
| `docker exec -it NAME sh` | Interactive shell in a running container |
| `docker inspect NAME` | Container/image/network metadata; may include secrets |
| `docker build -t NAME:TAG .` | Build an image from project context |
| `docker history NAME:TAG` | Build/image history |
| `docker network create NAME` | User-defined bridge network |
| `docker network inspect NAME` | Network membership and settings |
| `docker volume create NAME` | Persistent Docker-managed volume |
| `docker volume inspect NAME` | Volume information |
| `docker compose config --quiet` | Validate Compose configuration |
| `docker compose up -d --build` | Build and start stack |
| `docker compose ps` | Service status |
| `docker compose logs -f api` | Follow API logs |
| `docker compose exec api sh` | Shell in API container |
| `docker compose run --rm --no-deps api ...` | One-off process using API service image |
| `docker compose down` | Remove project containers/network while preserving the external volume |

# Practical interview review

1. **Image vs container?** An image is a packaged template; a container is an instance created from it.
2. **Why copy requirements before source?** To maximize reusable Docker dependency layers.
3. **Why `0.0.0.0`?** The service must listen on a container network interface to receive forwarded traffic.
4. **Why not `localhost` for PostgreSQL from FastAPI?** `localhost` points to FastAPI's own container. Use internal DNS.
5. **Bind mount vs named volume?** Host-backed live files vs Docker-managed persistent data.
6. **Why Redis plus PostgreSQL?** Fast short-lived cached answers plus durable history.
7. **Why healthchecks?** Running processes can still be unavailable; readiness and liveness are distinct.
8. **Does `depends_on` restart the API if Redis fails later?** No; it's primarily startup ordering. Engineer runtime recovery separately.
9. **What does rebuilding an image change?** Future containers using the new image; existing containers need recreation.
10. **What's next?** Day 5 adds an API-to-Redis job queue and a separate Python worker.

# Authoritative references

- Docker Desktop: <https://docs.docker.com/desktop/>
- Python guide: <https://docs.docker.com/guides/python/>
- Dockerfile reference: <https://docs.docker.com/reference/dockerfile/>
- Bind mounts: <https://docs.docker.com/engine/storage/bind-mounts/>
- Volumes: <https://docs.docker.com/engine/storage/volumes/>
- Bridge networking: <https://docs.docker.com/engine/network/drivers/bridge/>
- Compose quickstart: <https://docs.docker.com/compose/gettingstarted/>
- Compose service reference: <https://docs.docker.com/reference/compose-file/services/>
- Compose volumes: <https://docs.docker.com/reference/compose-file/volumes/>
- FastAPI Docker: <https://fastapi.tiangolo.com/deployment/docker/>

**End of Days 1–4.** Your Dockerized assistant is now ready for Day 5's background worker and asynchronous job processing.
