"""Reviewer reference for the changed deployment contract."""

from copy import deepcopy
import re


def configure(model, *, host_port, volume_name):
    if host_port is not None and (type(host_port) is not int or not 1024 <= host_port <= 65535):
        raise ValueError("Use an unprivileged integer host port or None")
    if not isinstance(volume_name, str) or re.fullmatch(r"cc08-[A-Za-z0-9_-]+", volume_name) is None:
        raise ValueError("Use an explicitly owned cc08- volume name")
    changed = deepcopy(model)
    api = changed["services"]["api"]
    if host_port is None:
        api.pop("ports", None)
    else:
        api["ports"] = [f"127.0.0.1:{host_port}:8000"]
    changed["volumes"]["pgdata"] = {"external": True, "name": volume_name}
    return changed
