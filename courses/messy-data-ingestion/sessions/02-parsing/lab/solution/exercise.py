"""Stream mixed source files into located records without silent loss.

Every item a reader yields is a dictionary with a ``kind``:

- ``record``: a parsed source record with its location.
- ``error``: one record that could not be parsed. Its boundary was trustworthy.
- ``blank``: an ignored blank physical line, counted rather than hidden.
- ``file_error``: the file, or its remainder, cannot be split into trustworthy records.
- ``file``: a file inventory event, including files with no record items.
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
            buffered = len(decoder.getstate()[0])
            try:
                decoder.decode(chunk)
            except UnicodeDecodeError as exc:
                return offset - buffered + exc.start
            offset += len(chunk)
        try:
            decoder.decode(b"", final=True)
        except UnicodeDecodeError:
            return offset - len(decoder.getstate()[0])
    return None


def read_jsonl(path):
    """Yield one item per physical line. Newline bytes are reliable boundaries in UTF-8."""
    number = 0
    with Path(path).open("rb") as handle:
        for line_no, raw in enumerate(handle, 1):
            if not raw.strip():
                yield _location(path, "blank", line=line_no)
                continue
            number += 1
            where = {"record_number": number, "line": line_no}
            try:
                text = raw.decode("utf-8")
            except UnicodeDecodeError as exc:
                yield _location(
                    path,
                    "error",
                    **where,
                    reason="encoding",
                    detail=str(exc),
                    raw=raw[:RAW_LIMIT].decode("utf-8", "replace"),
                )
                continue
            try:
                value = json.loads(text)
            except json.JSONDecodeError as exc:
                yield _location(
                    path,
                    "error",
                    **where,
                    reason="json_decode",
                    detail=exc.msg,
                    raw=text[:RAW_LIMIT],
                )
                continue
            if not isinstance(value, dict):
                yield _location(
                    path,
                    "error",
                    **where,
                    reason="not_object",
                    detail=type(value).__name__,
                    raw=text[:RAW_LIMIT],
                )
                continue
            yield _location(path, "record", **where, data=value)


def read_csv(path):
    """Yield header-mapped rows. Quoted fields may span several physical lines."""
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
    number = 0
    with Path(path).open(encoding="utf-8-sig", newline="") as handle:
        reader = csv.reader(handle, strict=True)
        try:
            header = next(reader, None)
        except csv.Error as exc:
            yield _location(
                path,
                "file_error",
                reason="csv_boundary_lost",
                line=1,
                detail=str(exc),
                records_before=0,
            )
            return
        if (
            not header
            or len(set(header)) != len(header)
            or any(not name.strip() for name in header)
        ):
            yield _location(
                path, "file_error", reason="bad_header", line=1, records_before=0
            )
            return
        consumed = reader.line_num
        while True:
            start = consumed + 1
            try:
                row = next(reader)
            except StopIteration:
                return
            except csv.Error as exc:
                # A damaged quote makes every later boundary untrustworthy.
                yield _location(
                    path,
                    "file_error",
                    reason="csv_boundary_lost",
                    line=start,
                    detail=str(exc),
                    records_before=number,
                )
                return
            consumed = reader.line_num
            if not row:
                yield _location(path, "blank", line=start)
                continue
            number += 1
            where = {"record_number": number, "line": start}
            if len(row) != len(header):
                yield _location(
                    path,
                    "error",
                    **where,
                    reason="field_count",
                    detail=f"expected {len(header)} fields, found {len(row)}",
                    raw=",".join(row)[:RAW_LIMIT],
                )
                continue
            yield _location(path, "record", **where, data=dict(zip(header, row)))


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
    """Yield items from every file in name order. Unsupported files are reported, never skipped."""
    for path in sorted(p for p in Path(root).iterdir() if p.is_file()):
        yield _location(path, "file")
        reader = READERS.get(path.suffix.lower())
        if reader is None:
            yield _location(
                path,
                "file_error",
                reason="unsupported_format",
                line=None,
                records_before=0,
            )
            continue
        records_before = 0
        try:
            for item in reader(path):
                if item["kind"] in {"record", "error"}:
                    records_before += 1
                yield item
        except OSError:
            yield _location(
                path,
                "file_error",
                reason="read_error",
                line=None,
                records_before=records_before,
            )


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
        if item["kind"] == "file":
            continue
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
