"""Stream mixed source files into located records without silent loss.

Every item a reader yields is a dictionary with a ``kind``:

- ``record``: a parsed source record with its location.
- ``error``: one record that could not be parsed. Its boundary was trustworthy.
- ``blank``: an ignored blank physical line, counted rather than hidden.
- ``file_error``: the file, or its remainder, cannot be split into trustworthy records.
"""

import codecs
import csv
import json
from pathlib import Path

RAW_LIMIT = 200
CHUNK_BYTES = 64 * 1024


def _location(path, kind, **fields):
    return {"kind": kind, "source_file": Path(path).name, **fields}


def check_utf8(path):
    """Return None for valid UTF-8, otherwise the first bad byte offset.

    Reads fixed-size chunks with an incremental decoder, so memory stays bounded.
    """
    decoder = codecs.getincrementaldecoder("utf-8")()
    offset = 0
    with Path(path).open("rb") as handle:
        while chunk := handle.read(CHUNK_BYTES):
            try:
                decoder.decode(chunk)
            except UnicodeDecodeError as exc:
                return offset + exc.start
            offset += len(chunk)
        try:
            decoder.decode(b"", final=True)
        except UnicodeDecodeError:
            return offset
    return None


def read_jsonl(path):
    """Independent task: yield located records, errors and blank lines.

    This adapted source fragment skips blank lines and hides parse errors inside
    record data. Replace it with the item contract in the module docstring.
    """
    with Path(path).open(encoding="utf-8") as handle:
        for line_no, line in enumerate(handle, 1):
            if not line.strip():
                continue
            try:
                yield _location(
                    path,
                    "record",
                    record_number=line_no,
                    line=line_no,
                    data=json.loads(line),
                )
            except json.JSONDecodeError as exc:
                yield _location(
                    path,
                    "record",
                    record_number=line_no,
                    line=line_no,
                    data={"_parse_error": str(exc), "_raw": line},
                )


def read_csv(path):
    """Independent task: strict quoting, logical record numbers, start lines and file errors.

    DictReader without strict mode can swallow the rest of a file into one field.
    """
    with Path(path).open(encoding="utf-8", newline="") as handle:
        for number, row in enumerate(csv.DictReader(handle), 1):
            yield _location(
                path, "record", record_number=number, line=number + 1, data=row
            )


def read_text(path):
    """Treat one text or Markdown file as one record. Its first heading is the title."""
    bad = check_utf8(path)
    if bad is not None:
        yield _location(
            path,
            "file_error",
            reason="decode_error",
            line=None,
            byte_offset=bad,
            records_before=0,
        )
        return
    text = Path(path).read_bytes().decode("utf-8")
    title = Path(path).stem
    for line in text.splitlines():
        if line.startswith("# "):
            title = line[2:].strip()
            break
    yield _location(
        path, "record", record_number=1, line=1, data={"title": title, "text": text}
    )


READERS = {".jsonl": read_jsonl, ".csv": read_csv, ".md": read_text, ".txt": read_text}


def read_directory(root):
    """Independent task: report unsupported files instead of skipping them."""
    for path in sorted(p for p in Path(root).iterdir() if p.is_file()):
        reader = READERS.get(path.suffix.lower())
        if reader is not None:
            yield from reader(path)


def summarize(items):
    """Count items by kind. Records read are parsed records plus record errors."""
    counts = {
        "files": set(),
        "records": 0,
        "record_errors": 0,
        "blank_lines": 0,
        "file_errors": 0,
    }
    for item in items:
        counts["files"].add(item["source_file"])
        if item["kind"] == "record":
            counts["records"] += 1
        elif item["kind"] == "error":
            counts["record_errors"] += 1
        elif item["kind"] == "blank":
            counts["blank_lines"] += 1
        else:
            counts["file_errors"] += 1
    counts["files"] = len(counts["files"])
    counts["records_read"] = counts["records"] + counts["record_errors"]
    return counts


def write_quarantine(items, path):
    """Write record errors and file errors as JSONL. Return the number written."""
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    written = 0
    with path.open("w", encoding="utf-8") as handle:
        for item in items:
            if item["kind"] in {"error", "file_error"}:
                handle.write(
                    json.dumps(item, ensure_ascii=False, sort_keys=True) + "\n"
                )
                written += 1
    return written
