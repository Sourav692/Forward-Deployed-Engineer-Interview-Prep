"""Run the combined project end to end under Compose and check each scenario.

  uv run --locked python courses/combined-project/verify.py --variant starter

Scenarios: a 429 with Retry-After and a transient 503 during export, a
malformed timestamp and an unmapped access scope during ingestion, a
redelivered (duplicate) export, an access-denied question, and a database and
cache restart. Only the cc09-combined project's own containers and volumes are
created and removed.
"""

import argparse
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import time
import urllib.error
import urllib.request

from crash_course_tools import load_exercise

PROJECT = Path(__file__).resolve().parent
ROOT = PROJECT.parents[1]
COMPOSE = ["docker", "compose", "-f", str(PROJECT / "compose.yaml")]
BASE = "http://127.0.0.1:" + os.environ.get("CC09_PORT", "18809")
EVIDENCE = ROOT / ".crash-course-artifacts/cc09"
results = []


def check(name, condition, detail=""):
    results.append({"check": name, "passed": bool(condition), "detail": detail})
    print(("PASS " if condition else "FAIL ") + name + (f": {detail}" if detail else ""), flush=True)
    return condition


def compose(*args, env=None, check_exit=True):
    run = subprocess.run(COMPOSE + list(args), capture_output=True, text=True, env=env)
    if check_exit and run.returncode:
        raise RuntimeError(f"docker compose {' '.join(args)} failed:\n{run.stdout}{run.stderr}")
    return run


def http(method, path, body=None):
    data = json.dumps(body).encode() if body is not None else None
    request = urllib.request.Request(BASE + path, data=data, method=method,
                                     headers={"Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(request, timeout=5) as response:
            return response.status, json.loads(response.read())
    except urllib.error.HTTPError as error:
        return error.code, json.loads(error.read() or b"{}")
    except (urllib.error.URLError, ConnectionError, TimeoutError):
        return None, {}


def wait_ready(seconds=60):
    deadline = time.monotonic() + seconds
    while time.monotonic() < deadline:
        if http("GET", "/ready")[0] == 200:
            return True
        time.sleep(1)
    return False


def read_report(service, name):
    with tempfile.TemporaryDirectory() as scratch:
        target = Path(scratch) / name
        compose("cp", f"{service}:/exchange/reports/{name}", str(target))
        return json.loads(target.read_text())


def glue_selfcheck(variant):
    """Fail before Docker when the selected glue is incomplete."""
    glue = load_exercise(PROJECT / "lab", variant=variant)
    try:
        glue.to_source_record({"id": "T-1", "title": "t", "status": "open"},
                               {"tenant": "alpha", "visibility_acl": {}})
    except NotImplementedError as error:
        check("glue implemented", False, str(error))
        return False
    return True


def scenarios(env):
    ask = lambda question: http("POST", "/ask", {"question": question})
    exported = read_report("export", "export.json")
    metrics = exported["metrics"]
    check("export lists and fetches all six tickets", exported["listed"] == 6 and exported["exported"] == 6,
          f"listed {exported['listed']}, exported {exported['exported']}")
    check("429 and 503 each retried once inside bounds",
          metrics["retries"] == 2 and metrics["status_classes"].get("4xx") == 1
          and metrics["status_classes"].get("5xx") == 1 and metrics["requests"] == 11,
          json.dumps(metrics, sort_keys=True))
    check("Retry-After delay honoured", exported["elapsed_seconds"] >= 1.0, f"{exported['elapsed_seconds']} s")

    ingested = read_report("ingest", "ingest.json")
    summary = ingested["summary"]
    check("ingestion counts reconcile",
          summary["records_read"] == 6 and summary["accepted"] == 4 and summary["duplicate"] == 0
          and summary["quarantined"] == 2 and summary["failed_files"] == 0,
          f"read {summary['records_read']} = accepted {summary['accepted']} + duplicate "
          f"{summary['duplicate']} + quarantined {summary['quarantined']}")
    check("malformed timestamp and unmapped access quarantined, not defaulted",
          summary["reasons"] == {"invalid_timestamp": 1, "missing_required": 1}, json.dumps(summary["reasons"]))
    check("restricted chunk retained with its ACL but excluded from the support corpus",
          ingested["chunks"] == 4 and ingested["corpus_lines"] == 3
          and ingested["excluded_acls"] == [["finance"]],
          f"chunks {ingested['chunks']}, corpus lines {ingested['corpus_lines']}, "
          f"excluded {ingested['excluded_acls']}")

    first = ask("Why does the VPN disconnect?")
    second = ask("Why does the VPN disconnect?")
    check("assistant answers from the ingested ticket", first[0] == 200 and "VPN" in first[1].get("answer", ""))
    check("second ask is a cache hit", second[1].get("cache_hit") is True and first[1].get("cache_hit") is False)
    denied = ask("Who approves payroll corrections?")
    check("finance-only ticket is not answerable by the support corpus",
          denied[1].get("answer") == "No matching information found.", denied[1].get("answer", ""))

    compose("stop", "postgres")
    outage = ask("Why does the laptop battery drain?")
    check("database outage returns 503, not a stale success", outage[0] == 503 and http("GET", "/ready")[0] == 503,
          f"ask {outage[0]}")
    compose("start", "postgres")
    check("assistant recovers after the database restarts", wait_ready())
    history = http("GET", "/history")[1].get("items", [])
    check("query history persisted across the restart",
          {"Why does the VPN disconnect?", "Who approves payroll corrections?"} <= {row["question"] for row in history},
          f"{len(history)} rows")
    compose("restart", "redis")
    check("assistant recovers after the cache restarts", wait_ready())
    after = ask("Why does the VPN disconnect?")
    check("cache is disposable: restart forces a recompute with the same answer",
          after[1].get("cache_hit") is False and after[1].get("answer") == first[1].get("answer"))

    documents = http("GET", "/documents")[1].get("total")
    compose("run", "--rm", "--no-deps", "export", "python", "courses/combined-project/bridge.py", "export",
            "--base-url", "http://tickets:8080", "--state", "/exchange/state/tickets.json",
            "--out", "/exchange/inbox/tickets-export-redelivered.jsonl",
            "--report", "/exchange/reports/export-redelivered.json", env=env)
    compose("run", "--rm", "--no-deps", "ingest", env=env)
    again = read_report("api", "export-redelivered.json")
    check("redelivery resumes from the completed checkpoint (no list calls)",
          again["exported"] == 6 and again["metrics"]["requests"] == 6, json.dumps(again["metrics"], sort_keys=True))
    rerun = read_report("api", "ingest.json")["summary"]
    check("duplicate export creates no new documents",
          rerun["records_read"] == 12 and rerun["duplicate"] == 4 and rerun["new"] == 0
          and rerun["unchanged"] == 4 and rerun["quarantined"] == 4,
          f"duplicate {rerun['duplicate']}, new {rerun['new']}, unchanged {rerun['unchanged']}")
    check("assistant corpus unchanged after redelivery", http("GET", "/documents")[1].get("total") == documents,
          f"{documents} facts")


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--variant", choices=("starter", "solution"), default="starter")
    parser.add_argument("--keep", action="store_true", help="leave the stack running for inspection")
    args = parser.parse_args()
    if not glue_selfcheck(args.variant):
        return 1
    env = {**os.environ, "CC09_VARIANT": args.variant}
    compose("down", "--volumes", "--remove-orphans", check_exit=False)
    try:
        up = compose("up", "-d", "--build", "--wait", "api", env=env, check_exit=False)
        if not check("stack starts after export and ingest jobs succeed", up.returncode == 0):
            print(compose("logs", "export", "ingest", check_exit=False).stdout[-3000:])
            return 1
        scenarios(env)
    except RuntimeError as error:
        check("compose command", False, str(error)[-1500:])
    finally:
        EVIDENCE.mkdir(parents=True, exist_ok=True)
        (EVIDENCE / f"verify-{args.variant}.json").write_text(json.dumps(results, indent=2) + "\n")
        if not args.keep:
            compose("down", "--volumes", "--remove-orphans", check_exit=False)
    failed = [row["check"] for row in results if not row["passed"]]
    print(f"{len(results) - len(failed)} passed, {len(failed)} failed")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
