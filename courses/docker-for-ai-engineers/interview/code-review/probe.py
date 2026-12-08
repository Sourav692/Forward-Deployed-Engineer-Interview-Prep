"""Inspect a selected Compose file without starting services or deleting state."""

import argparse
import json
from pathlib import Path
import subprocess

HERE = Path(__file__).resolve().parent


def inspect(path):
    result = subprocess.run(
        ["docker", "compose", "--project-directory", str(HERE), "-p", "cc08-review", "-f", str(path), "config", "--format", "json"],
        check=True, capture_output=True, text=True,
    )
    model = json.loads(result.stdout)
    api = model["services"]["api"]
    postgres = model["services"]["postgres"]
    env = api.get("environment", {})
    health = " ".join(api.get("healthcheck", {}).get("test", []))
    checks = {
        "database_route": env.get("PGHOST") == "postgres" and str(env.get("PGPORT")) == "5432",
        "cache_route": env.get("CACHE_HOST") == "redis",
        "readiness_probe": "http://127.0.0.1:8000/ready" in health,
        "healthy_dependencies": all(
            api.get("depends_on", {}).get(name, {}).get("condition") == "service_healthy"
            for name in ["postgres", "redis"]
        ),
        "non_root": api.get("user") == "10001:10001",
        "loopback_publication": len(api.get("ports", [])) == 1 and all(
            port.get("host_ip") == "127.0.0.1" and port.get("target") == 8000
            for port in api.get("ports", [])
        ),
        "external_history": model.get("volumes", {}).get("pgdata", {}).get("external") is True,
        "database_mount": any(
            mount.get("source") == "pgdata" and mount.get("target") == "/var/lib/postgresql/data"
            for mount in postgres.get("volumes", [])
        ),
    }
    return {"checks": checks, "failed": [name for name, passed in checks.items() if not passed]}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--variant", choices=["a", "b"], default="a")
    parser.add_argument("--candidate", type=Path)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    path = args.candidate or HERE / ("bad-" + args.variant + ".yaml")
    observed = inspect(path.resolve())
    print(json.dumps(observed, indent=2))
    raise SystemExit(1 if args.check and observed["failed"] else 0)
