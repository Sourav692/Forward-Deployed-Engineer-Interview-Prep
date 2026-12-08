"""Complete the container hostname selection without changing cache identity."""

import hashlib
import os


def connection_hosts():
    return {"postgres":"day3-postgres", "redis":"day3-redis"}


def cache_key(question):
    return "answer:" + hashlib.sha256(question.strip().lower().encode("utf-8")).hexdigest()


def delay_seconds(value):
    return value
