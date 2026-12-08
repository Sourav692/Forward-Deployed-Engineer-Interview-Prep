"""Three-service checkpoint with explicit DNS, history, and cache lifecycles."""

from contextlib import asynccontextmanager
import asyncio
import os
from pathlib import Path

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
import psycopg
from psycopg.rows import dict_row
import redis

from crash_course_tools import load_exercise
from app.assistant import answer_question, load_document

LAB = Path(__file__).resolve().parents[1]
exercise = load_exercise(LAB, variant=os.environ.get("LAB_VARIANT", "starter"))
HOSTS = exercise.connection_hosts()
DOCUMENT = Path(os.environ.get("DOCUMENT_PATH", "/data/knowledge.txt"))
TTL = int(os.environ.get("CACHE_TTL_SECONDS", "60"))
cache = redis.Redis(host=HOSTS["redis"], decode_responses=True, socket_timeout=2, socket_connect_timeout=2)


def connection(application_name="cc05-d04"):
    return psycopg.connect(host=HOSTS["postgres"], dbname=os.environ["POSTGRES_DB"],
                          user=os.environ["POSTGRES_USER"], password=os.environ["POSTGRES_PASSWORD"],
                          application_name=application_name, connect_timeout=2, options="-c statement_timeout=2000")


@asynccontextmanager
async def lifespan(app):
    for attempt in range(20):
        try:
            with connection() as conn:
                conn.execute("CREATE TABLE IF NOT EXISTS question_history (id BIGSERIAL PRIMARY KEY, question TEXT NOT NULL, answer TEXT NOT NULL, cache_hit BOOLEAN NOT NULL, created_at TIMESTAMPTZ DEFAULT NOW())")
            break
        except psycopg.OperationalError:
            if attempt == 19:
                raise
            await asyncio.sleep(1)
    yield


app = FastAPI(title="D04 document assistant", lifespan=lifespan)


class Question(BaseModel):
    question: str = Field(min_length=1, max_length=1000)


@app.get("/health")
def health():
    return {"status": "healthy", "version": "d04-checkpoint"}


@app.get("/ready")
def ready():
    try:
        with connection() as conn:
            conn.execute("SELECT 1")
        cache.ping()
        return {"status": "ready"}
    except (psycopg.Error, redis.RedisError) as exc:
        raise HTTPException(503, "Dependency unavailable") from exc


@app.get("/documents")
def documents():
    try:
        facts = load_document(DOCUMENT)
        return {"total": len(facts), "facts": facts}
    except OSError as exc:
        raise HTTPException(503, "Document unavailable") from exc


@app.post("/ask")
def ask(request: Question):
    try:
        key = exercise.cache_key(request.question)
        answer = cache.get(key)
        hit = answer is not None
        if not hit:
            answer = answer_question(request.question, load_document(DOCUMENT))
            cache.setex(key, TTL, answer)
        with connection() as conn:
            conn.execute("INSERT INTO question_history (question, answer, cache_hit) VALUES (%s, %s, %s)",
                         (request.question, answer, hit))
        return {"question": request.question, "answer": answer, "cache_hit": hit, "source": DOCUMENT.name}
    except OSError as exc:
        raise HTTPException(503, "Document unavailable") from exc
    except (psycopg.Error, redis.RedisError) as exc:
        raise HTTPException(503, "Database or cache unavailable") from exc


@app.get("/history")
def history():
    try:
        with connection() as conn:
            with conn.cursor(row_factory=dict_row) as cursor:
                cursor.execute("SELECT id, question, answer, cache_hit, created_at FROM question_history ORDER BY id DESC LIMIT 20")
                return {"items": cursor.fetchall()}
    except psycopg.Error as exc:
        raise HTTPException(503, "Database unavailable") from exc


@app.post("/slow-ask")
async def slow_ask(request: Question, delay: float = 2):
    try:
        seconds = exercise.delay_seconds(delay)
    except ValueError as error:
        raise HTTPException(400, str(error)) from error
    conn = connection(application_name="cc05-d04-slow")
    try:
        print("slow_started", flush=True)
        with conn:
            await asyncio.sleep(seconds)
            answer = answer_question(request.question, load_document(DOCUMENT))
            conn.execute("INSERT INTO question_history (question, answer, cache_hit) VALUES (%s, %s, %s)",
                         (request.question, answer, False))
        print("slow_completed", flush=True)
        return {"answer": answer, "completed": True}
    finally:
        conn.close()
        print("slow_connection_closed", flush=True)
