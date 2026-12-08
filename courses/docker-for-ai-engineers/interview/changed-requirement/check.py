"""Exercise a selected deployment adapter and ask Compose to validate its output."""

import argparse
from copy import deepcopy
import json
from pathlib import Path
import subprocess
import tempfile

import yaml
from crash_course_tools import load_module

HERE = Path(__file__).resolve().parent


def check(candidate, variant, *, compose=False):
    # The healthy model is supplied input, never a candidate implementation.
    model = yaml.safe_load((HERE / "base.yaml").read_text())
    model["services"]["api"]["labels"] = {"review": "retain-this-value"}
    before = deepcopy(model)
    port = 18818 if variant == "a" else None
    volume = "cc08-mock-" + variant
    module = load_module(candidate)
    changed = module.configure(model, host_port=port, volume_name=volume)
    assert model == before, "The supplied model was mutated"
    expected = deepcopy(before)
    if port is None:
        expected["services"]["api"].pop("ports", None)
    else:
        expected["services"]["api"]["ports"] = [f"127.0.0.1:{port}:8000"]
    expected["volumes"]["pgdata"] = {"external": True, "name": volume}
    assert changed == expected, "Change only publication and the external volume reference"
    changed["services"]["api"]["labels"]["review"] = "changed-after-return"
    assert model == before, "Nested objects must also be independent"
    for invalid in [True, 0, 1023, 65536, "18818", 18818.5]:
        try:
            module.configure(model, host_port=invalid, volume_name=volume)
        except ValueError:
            pass
        else:
            raise AssertionError("Invalid host port was accepted")
    for invalid in ["", "other-project", "cc08-../data", None]:
        try:
            module.configure(model, host_port=port, volume_name=invalid)
        except ValueError:
            pass
        else:
            raise AssertionError("Ambiguous volume ownership was accepted")
    if compose:
        output = module.configure(model, host_port=port, volume_name=volume)
        # Resolve only the supplied relative paths for the temporary config file.
        api = output["services"]["api"]
        api["env_file"] = [str((HERE / path).resolve()) for path in api["env_file"]]
        api["volumes"] = [str((HERE / item.split(":", 1)[0]).resolve()) + ":/data:ro" for item in api["volumes"]]
        postgres = output["services"]["postgres"]
        postgres["env_file"] = [str((HERE / path).resolve()) for path in postgres["env_file"]]
        with tempfile.TemporaryDirectory(prefix="cc08-compose-") as scratch:
            path = Path(scratch) / "compose.json"
            path.write_text(json.dumps(output))
            subprocess.run(["docker", "compose", "-p", "cc08-change", "-f", str(path), "config", "--quiet"], check=True)
    return {"variant": variant, "publication": "loopback" if port else "internal_only", "checks": "pass"}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--variant", choices=["a", "b"], default="a")
    parser.add_argument("--candidate", type=Path, default=HERE / "starter/exercise.py")
    parser.add_argument("--compose", action="store_true")
    args = parser.parse_args()
    print(json.dumps(check(args.candidate.resolve(), args.variant, compose=args.compose), indent=2))
