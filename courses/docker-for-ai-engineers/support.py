"""Host-side Docker lab utilities with bounded probes and ownership checks."""
import importlib.util
import json
from pathlib import Path
import subprocess
import time
import urllib.error
import urllib.request


def command(*args, check=True, cwd=None, env=None):
    result = subprocess.run(list(map(str, args)), check=False, capture_output=True, text=True, cwd=cwd, env=env)
    if check and result.returncode:
        raise RuntimeError(f"Command failed: {args[0:3]}\n{result.stderr[-2500:]}")
    return result


def docker(*args, **kwargs):
    return command("docker", *args, **kwargs)


def owned(kind, name, label):
    result = docker(kind, "inspect", name, check=False)
    if result.returncode:
        # A daemon failure must not be treated as permission to create/remove resources.
        docker("info")
        return False
    item = json.loads(result.stdout)[0]
    labels = item.get("Config", {}).get("Labels", {}) if kind == "container" else item.get("Labels", {})
    if (labels or {}).get("fde.lab") != label:
        raise RuntimeError(f"Refusing conflicting resource without lab ownership: {name}")
    return True


def remove(name, label):
    if owned("container", name, label):
        docker("rm", "-f", name)


_MISSING = object()

def request(port, path, data=_MISSING):
    encoded = None if data is _MISSING else json.dumps(data).encode()
    req = urllib.request.Request(f"http://127.0.0.1:{port}{path}", data=encoded,
                                 headers={"Content-Type":"application/json"})
    try:
        with urllib.request.urlopen(req, timeout=8) as response:
            return response.status, json.load(response)
    except urllib.error.HTTPError as error:
        return error.code, json.load(error)


def wait(port, path="/health", seconds=45):
    deadline = time.monotonic() + seconds
    while time.monotonic() < deadline:
        try:
            if request(port,path)[0] == 200:
                return
        except (OSError, ValueError):
            pass
        time.sleep(0.2)
    raise TimeoutError(f"No healthy response on port {port}{path}; inspect lab logs")
