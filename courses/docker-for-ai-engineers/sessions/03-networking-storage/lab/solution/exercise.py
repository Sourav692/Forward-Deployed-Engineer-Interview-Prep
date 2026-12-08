"""Complete the container hostname selection without changing cache identity."""

import hashlib
import os


def connection_hosts():
    return {"postgres": os.environ.get("PGHOST", "day3-postgres"),
            "redis": os.environ.get("CACHE_HOST", "day3-redis")}


def cache_key(question):
    return "answer:" + hashlib.sha256(question.strip().lower().encode("utf-8")).hexdigest()
