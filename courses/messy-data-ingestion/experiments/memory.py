"""Optional measurement of Python traced allocations for streaming versus retaining rows."""

import argparse
import gc
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import tracemalloc
from crash_course_tools import load_module

c = load_module(Path(__file__).resolve().parents[1] / "support.py")


def measure(path, retain):
    gc.collect()
    tracemalloc.start()
    if retain:
        rows = list(c.parse.read_jsonl(path))
        count = len(rows)
    else:
        count = sum(1 for _ in c.parse.read_jsonl(path))
    _, peak = tracemalloc.get_traced_memory()
    tracemalloc.stop()
    return {"rows": count, "peak_python_bytes": peak}


def experiment(count):
    if type(count) is not int or not 1 <= count <= 100000:
        raise ValueError("Choose 1 through 100000 fictional rows")
    with TemporaryDirectory(prefix="ingestion-memory-") as directory:
        path = Path(directory) / "synthetic.jsonl"
        with path.open("w") as handle:
            for number in range(count):
                handle.write(
                    json.dumps({"id": number, "body": "Fictional export text. " * 12})
                    + "\n"
                )
        return {
            "stream": measure(path, False),
            "retain": measure(path, True),
            "limit": "Python traced allocations, not OS RSS or full-pipeline bounded-memory certification",
        }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--rows", type=int, default=10000)
    print(json.dumps(experiment(parser.parse_args().rows), indent=2))
