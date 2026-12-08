"""Connect the R06 ticket client, the I06 ingestion pipeline and the D04 assistant.

Two commands run as one-shot Compose jobs:

  export  list tickets through the R06 client, fetch each detail and write a
          source export plus a request report.
  ingest  run the I06 pipeline on the export inbox, check reconciliation and
          derive the assistant's single-scope corpus from the published run.

The selected glue comes from lab/starter or lab/solution (BRIDGE_VARIANT).
"""

import argparse
import json
import os
from pathlib import Path
import sys
import tempfile
import time

from crash_course_tools import load_exercise, load_module

PROJECT = Path(__file__).resolve().parent
COURSES = PROJECT.parent
exercise = load_exercise(
    PROJECT / "lab", variant=os.environ.get("BRIDGE_VARIANT", "starter")
)


def write_atomic(path, text):
    path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(
        "w", encoding="utf-8", dir=path.parent, prefix=path.name + ".", delete=False
    ) as handle:
        handle.write(text)
        temporary = Path(handle.name)
    os.replace(temporary, path)


def export(args):
    r06 = load_module(
        COURSES / "resilient-api-integrations/sessions/06-capstone/lab/solution/exercise.py"
    )
    c = r06.c

    class Exporter(r06.IntegrationClient):
        def decode_ticket(self, value):
            core = super().decode_ticket(value)
            try:
                return exercise.decode_detail(value, core)
            except ValueError as error:
                raise c.LegacyBadResponse(str(error)) from None

    policy = json.loads(args.policy.read_text(encoding="utf-8"))
    started = time.monotonic()
    client = Exporter(
        args.base_url,
        os.environ["TICKETS_READ_TOKEN"],
        principal="reader",
        max_attempts=3,
        attempt_timeout=2,
    )
    listed = client.list_tickets(args.state, page_size=2, budget=args.budget)
    records, rejected = [], []
    for item in listed:
        try:
            detail = client.get_ticket(item["id"], budget=5)
        except c.LegacyBadResponse as error:
            rejected.append({"id": item["id"], "reason": str(error)})
            continue
        records.append(exercise.to_source_record(detail, policy))
    write_atomic(args.out, "".join(json.dumps(row, sort_keys=True) + "\n" for row in records))
    metrics = {key: client.metrics[key] for key in ("requests", "retries", "operations", "failures", "status_classes")}
    report = {
        "export": args.out.name,
        "listed": len(listed),
        "exported": len(records),
        "rejected": rejected,
        "metrics": metrics,
        "elapsed_seconds": round(time.monotonic() - started, 3),
    }
    write_atomic(args.report, json.dumps(report, indent=2, sort_keys=True) + "\n")
    print(json.dumps(report, sort_keys=True))
    return 0


def ingest(args):
    i06 = load_module(
        COURSES / "messy-data-ingestion/sessions/06-chunking-export/lab/solution/exercise.py"
    )
    result = i06.run_pipeline(args.inbox, args.output, contract_path=args.contract)
    summary = result["summary"]
    known = summary["accepted"] + summary["duplicate"] + summary["quarantined"]
    if summary["records_read"] != known or summary["failed_files"]:
        print(f"Unreconciled run {result['run']}: {json.dumps(summary)}", file=sys.stderr)
        return 1
    run = Path(result["run"])
    with (run / "chunks.jsonl").open(encoding="utf-8") as handle:
        chunks = [json.loads(line) for line in handle if line.strip()]
    lines = exercise.derive_corpus(chunks, tenant=args.tenant, scope=args.scope)
    if not lines:
        print("No chunk is readable by this scope; corpus not replaced", file=sys.stderr)
        return 1
    write_atomic(args.corpus, "".join(line + "\n" for line in lines))
    report = {
        "run": run.name,
        "summary": summary,
        "chunks": len(chunks),
        "corpus_lines": len(lines),
        "excluded_acls": sorted({tuple(row.get("acl") or []) for row in chunks if not any(
            " ".join(row["text"].split()) == line for line in lines)}),
        "corpus_scope": {"tenant": args.tenant, "scope": args.scope},
    }
    write_atomic(args.report, json.dumps(report, indent=2, sort_keys=True) + "\n")
    print(json.dumps(report, sort_keys=True))
    return 0


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    commands = parser.add_subparsers(dest="command", required=True)
    one = commands.add_parser("export")
    one.add_argument("--base-url", required=True)
    one.add_argument("--policy", type=Path, default=PROJECT / "fixtures/export-policy.json")
    one.add_argument("--state", type=Path, required=True)
    one.add_argument("--out", type=Path, required=True)
    one.add_argument("--report", type=Path, required=True)
    one.add_argument("--budget", type=float, default=15)
    two = commands.add_parser("ingest")
    two.add_argument("--inbox", type=Path, required=True)
    two.add_argument("--output", type=Path, required=True)
    two.add_argument("--contract", type=Path, default=PROJECT / "fixtures/contract.json")
    two.add_argument("--corpus", type=Path, required=True)
    two.add_argument("--report", type=Path, required=True)
    two.add_argument("--tenant", required=True)
    two.add_argument("--scope", required=True)
    args = parser.parse_args(argv)
    return export(args) if args.command == "export" else ingest(args)


if __name__ == "__main__":
    raise SystemExit(main())
