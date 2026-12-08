"""Independent task: localhost belongs to this container, not its neighbors."""

import hashlib


def connection_hosts():
    return {"postgres": "localhost", "redis": "localhost"}


def cache_key(question):
    return "answer:" + hashlib.sha256(question.strip().lower().encode("utf-8")).hexdigest()
