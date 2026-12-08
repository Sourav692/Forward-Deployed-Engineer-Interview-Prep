"""Run the D03 manual-container checkpoint and observable failure checks.

All resources use the cc03-d03 namespace and an ownership label. Stop preserves
the database volume. No command prunes the user's other Docker resources.
"""

import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import time
import urllib.error
import urllib.request
import uuid

from crash_course_tools import find_repo

LAB = Path(__file__).resolve().parent
ROOT = find_repo(LAB)
PREFIX = "cc03-d03"
NETWORK = PREFIX + "-net"
VOLUME = PREFIX + "-pgdata"
IMAGE = "fde-cc03-d03:pilot"
POSTGRES = PREFIX + "-postgres"
REDIS = PREFIX + "-redis"
API = PREFIX + "-api"
LABEL = "fde.lab=cc03-d03"


def docker(*args, check=True):
    return subprocess.run(["docker", *map(str, args)], check=check, capture_output=True, text=True)


def owned(kind, name):
    result = docker(kind, "inspect", name, check=False)
    if result.returncode:
        return False
    data = json.loads(result.stdout)[0]
    labels = data.get("Config", {}).get("Labels", {}) if kind == "container" else data.get("Labels", {})
    if (labels or {}).get("fde.lab") != "cc03-d03":
        raise RuntimeError(f"Resource {name} exists without this lab's ownership label")
    return True


def remove_container(name):
    if owned("container", name):
        docker("rm", "-f", name)


def start_database():
    if not owned("container", POSTGRES):
        docker("run", "-d", "--name", POSTGRES, "--label", LABEL, "--network", NETWORK,
               "--network-alias", "day3-postgres", "--env-file", LAB / ".env.example",
               "--mount", f"type=volume,source={VOLUME},target=/var/lib/postgresql/data", "postgres:17")
    else:
        docker("start", POSTGRES)
    for _ in range(80):
        if docker("exec", POSTGRES, "pg_isready", "-U", "aiuser", "-d", "aidb", check=False).returncode == 0:
            return
        time.sleep(0.25)
    raise TimeoutError("PostgreSQL did not become ready; inspect its lab container logs")


def build():
    subprocess.run(["docker", "build", "-t", IMAGE, "-f", str(LAB / "Dockerfile"), str(ROOT)], check=True)


def start(variant="starter", port=18803, ttl=60):
    if ttl < 1:
        raise ValueError("TTL must be positive")
    docker("info")
    if not owned("network", NETWORK):
        docker("network", "create", "--label", LABEL, NETWORK)
    if not owned("volume", VOLUME):
        docker("volume", "create", "--label", LABEL, VOLUME)
    start_database()
    if not owned("container", REDIS):
        docker("run", "-d", "--name", REDIS, "--label", LABEL, "--network", NETWORK,
               "--network-alias", "day3-redis", "redis:7-alpine")
    else:
        docker("start", REDIS)
    remove_container(API)
    docker("run", "-d", "--name", API, "--label", LABEL, "--network", NETWORK,
           "--env-file", LAB / ".env.example", "-e", f"LAB_VARIANT={variant}",
           "-e", f"CACHE_TTL_SECONDS={ttl}", "-p", f"127.0.0.1:{port}:8000",
           "--mount", f"type=bind,source={LAB / 'fixtures'},target=/data,readonly", IMAGE)
    print(f"Started {variant} checkpoint at http://127.0.0.1:{port}; inspect {API} logs for startup failures.")


def request(path, port, question=None):
    data = None if question is None else json.dumps({"question": question}).encode()
    req = urllib.request.Request(f"http://127.0.0.1:{port}{path}", data=data,
                                 headers={"Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=5) as response:
            return response.status, json.load(response)
    except urllib.error.HTTPError as exc:
        return exc.code, json.load(exc)


def wait_ready(port):
    for _ in range(80):
        try:
            if request("/ready", port)[0] == 200:
                return
        except (urllib.error.URLError, TimeoutError, ConnectionError):
            pass
        time.sleep(0.25)
    raise TimeoutError("API is not ready; inspect the selected variant and container logs")


def history_count():
    return int(docker("exec", POSTGRES, "psql", "-U", "aiuser", "-d", "aidb", "-Atc",
                      "SELECT COUNT(*) FROM question_history").stdout.strip())


def verify(port):
    for kind, name in [("container", API), ("container", POSTGRES), ("container", REDIS), ("volume", VOLUME)]:
        if not owned(kind, name):
            raise RuntimeError(f"Missing lab resource: {name}")
    wait_ready(port)
    ttl = int(docker("exec", API, "printenv", "CACHE_TTL_SECONDS").stdout)
    if ttl > 5:
        raise ValueError("For the short automated TTL check, start with --ttl 2 (the normal teaching default is 60)")
    names = json.loads(docker("exec", API, "python", "-c",
        "import socket,json; print(json.dumps({n:socket.gethostbyname(n) for n in ['day3-postgres','day3-redis']}))").stdout)
    wrong_local = docker("exec", API, "python", "-c",
                         "import socket; socket.create_connection(('127.0.0.1',5432),timeout=1)", check=False)
    assert wrong_local.returncode != 0 and "ConnectionRefusedError" in wrong_local.stderr
    wrong_name = docker("exec", API, "python", "-c",
                        "import socket; socket.gethostbyname('redis-server')", check=False)
    assert wrong_name.returncode != 0 and "gaierror" in wrong_name.stderr
    before = history_count()
    # Only this labelled, dedicated cache is cleared to make cold/hit evidence reproducible.
    docker("exec", REDIS, "redis-cli", "FLUSHDB")
    first = request("/ask", port, "What is Docker Compose?")[1]
    second = request("/ask", port, "What is Docker Compose?")[1]
    assert first["cache_hit"] is False and second["cache_hit"] is True
    assert first["answer"] == "Docker Compose defines and runs multi-container applications."
    key = "answer:" + hashlib.sha256(b"what is docker compose?").hexdigest()
    remaining_ttl = int(docker("exec", REDIS, "redis-cli", "TTL", key).stdout)
    assert 0 <= remaining_ttl <= ttl
    path = LAB / "fixtures/knowledge.txt"
    original = path.read_text()
    token = "probe" + uuid.uuid4().hex
    question = f"What is {token}?"
    try:
        missing = request("/ask", port, question)[1]
        fact = f"{token} means a newly mounted fact."
        path.write_text(original + "\n" + fact + "\n")
        for _ in range(40):
            if fact in request("/documents", port)[1]["facts"]:
                break
            time.sleep(0.05)  # Docker Desktop may relay host filesystem changes asynchronously.
        else:
            raise AssertionError("Host file edit did not become visible through the bind mount")
        stale = request("/ask", port, question)[1]
        assert stale["cache_hit"] is True and stale["answer"] == missing["answer"]
        time.sleep(ttl + 0.2)
        fresh = request("/ask", port, question)[1]
        assert fresh["cache_hit"] is False and fresh["answer"] == fact
    finally:
        path.write_text(original)
    committed = history_count()
    remove_container(POSTGRES)
    start_database()
    assert history_count() == committed and committed >= before + 5
    wait_ready(port)
    docker("stop", REDIS)
    assert request("/health", port)[0] == 200 and request("/ready", port)[0] == 503
    docker("start", REDIS)
    wait_ready(port)
    denied = docker("exec", API, "python", "-c",
                    "from pathlib import Path; Path('/protected/probe').write_text('denied')", check=False)
    assert denied.returncode != 0 and "PermissionError" in denied.stderr
    docker("exec", API, "python", "-c", "from pathlib import Path; Path('/tmp/probe').write_text('allowed')")
    readonly = docker("exec", API, "python", "-c",
                      "from pathlib import Path; Path('/data/probe').write_text('denied')", check=False)
    assert readonly.returncode != 0 and "Read-only file system" in readonly.stderr
    return {"dns": names, "wrong_localhost_rejected": True, "wrong_alias_rejected": True,
            "cache_cold_then_hit": True, "observed_ttl": remaining_ttl,
            "mounted_edit_visible": True, "stale_until_expiry": True,
            "history_before": before, "history_after_recreation": committed,
            "liveness_readiness_split": True, "nonroot_permission_failure": True,
            "writable_tmp_fix": True, "readonly_mount": True, "source_fixture_restored": path.read_text() == original}


def stop():
    for name in (API, POSTGRES, REDIS):
        remove_container(name)
    if owned("network", NETWORK):
        docker("network", "rm", NETWORK)
    print(f"Stopped lab containers and network. Preserved database volume {VOLUME}.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("build", "start", "verify", "stop"))
    parser.add_argument("--variant", choices=("starter", "solution"), default="starter")
    parser.add_argument("--port", type=int, default=18803)
    parser.add_argument("--ttl", type=int, default=60)
    args = parser.parse_args()
    if args.action == "build":
        build()
    elif args.action == "start":
        start(args.variant, args.port, args.ttl)
    elif args.action == "verify":
        print(json.dumps(verify(args.port), indent=2))
    else:
        stop()
