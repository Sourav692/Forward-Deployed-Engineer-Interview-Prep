"""Complete the container hostname selection without changing cache identity."""

import hashlib
import os


def connection_hosts():
    return {"postgres": os.environ.get("PGHOST", "day3-postgres"),
            "redis": os.environ.get("CACHE_HOST", "day3-redis")}


def cache_key(question):
    return "answer:" + hashlib.sha256(question.strip().lower().encode("utf-8")).hexdigest()


def delay_seconds(value):
    import math
    if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value) or not 0 <= value <= 10:
        raise ValueError("delay must be finite and between zero and ten seconds")
    return float(value)
