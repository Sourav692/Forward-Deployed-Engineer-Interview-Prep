"""Inspect the selected candidate using fictional inputs, shared by CLI and notebooks."""

import json
from pathlib import Path
from tempfile import TemporaryDirectory
from crash_course_tools import load_exercise, load_module

COURSE = Path(__file__).resolve().parent
c = load_module(COURSE / "support.py")
CONTRACT = json.loads((COURSE / "corpus/contract.json").read_text())


def observe(lab, variant="starter"):
    lab = Path(lab).resolve()
    exercise = load_exercise(lab, variant=variant)
    name = lab.parent.name
    if name.startswith("01"):
        return {
            "dictionary": exercise.data_dictionary(),
            "profile": exercise.profile(COURSE / "corpus/inbox"),
            "contract_questions": exercise.review_contract(CONTRACT),
        }
    if name.startswith("02"):
        items = []
        failure = None
        try:
            for item in exercise.read_directory(COURSE / "corpus/inbox"):
                items.append(item)
        except (OSError, UnicodeError, ValueError) as error:
            failure = type(error).__name__
        return {
            "summary": exercise.summarize(items),
            "observed_exception": failure,
            "locations": [
                {
                    key: row[key]
                    for key in [
                        "kind",
                        "source_file",
                        "record_number",
                        "line",
                        "reason",
                    ]
                    if key in row
                }
                for row in items
            ],
        }
    if name.startswith("03"):
        records, rejected, raised = [], [], []
        for item in c.parse.read_directory(COURSE / "corpus/inbox"):
            if item["kind"] != "record":
                continue
            source = CONTRACT["files"][item["source_file"]]
            try:
                result = exercise.canonicalize(item, CONTRACT["sources"][source])
            except (TypeError, ValueError) as error:
                raised.append(
                    {
                        "file": item["source_file"],
                        "record": item["record_number"],
                        "error": type(error).__name__,
                    }
                )
                continue
            if result["issues"]:
                rejected.append(
                    {
                        "file": item["source_file"],
                        "record": item["record_number"],
                        "issues": result["issues"],
                    }
                )
            else:
                records.append(result["record"])
        example = "# Steps\r\n\r\n    Keep indentation.  \r\n\r\nLast paragraph.\r\n"
        return {
            "accepted": len(records),
            "rejected": rejected,
            "raised": raised,
            "normalised_example": exercise.normalize_text(example),
            "sample": records[0] if records else None,
        }
    if name.startswith("05"):
        first = exercise.process(
            c.parse.read_directory(COURSE / "corpus/inbox"),
            CONTRACT,
            ingested_at="2026-12-08T00:00:00Z",
        )
        with TemporaryDirectory(prefix="ingestion-i05-") as directory:
            output = Path(directory)
            exercise.publish(first, output)
            current = (
                (output / "CURRENT").read_bytes()
                if (output / "CURRENT").exists()
                else None
            )
            interrupted = False
            try:
                exercise.publish(first, output, fail_after=2)
            except OSError:
                interrupted = True
            after = (
                (output / "CURRENT").read_bytes()
                if (output / "CURRENT").exists()
                else None
            )
            previous = exercise.read_previous(output)
        return {
            "summary": first["summary"],
            "outcomes": first["outcomes"],
            "interruption_observed": interrupted,
            "pointer_preserved": current is not None and current == after,
            "published_revisions": len(previous),
        }
    if name.startswith("06"):
        with TemporaryDirectory(prefix="ingestion-i06-") as directory:
            report = exercise.run_pipeline(
                COURSE / "corpus/inbox",
                Path(directory) / "output",
                ingested_at="2026-12-08T00:00:00Z",
            )
            run = Path(report["run"])
            chunks = [
                json.loads(line)
                for line in (run / "chunks.jsonl").read_text().splitlines()
            ]
            return {
                "summary": report["summary"],
                "exit_code": report["exit_code"],
                "first_chunks": chunks[:2],
            }
    raise ValueError("I04 has its preserved focused experiment runner")
