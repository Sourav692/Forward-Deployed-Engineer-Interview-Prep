"""Profile observed source evidence and review explicit mapping decisions."""

from collections import Counter
from pathlib import Path
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError
from crash_course_tools import load_module

COURSE = Path(__file__).resolve().parents[4]
c = load_module(COURSE / "support.py")
FIELDS = {
    "doc_id": "Stable scoped business identity or declared content fallback",
    "source_system": "Declared source namespace",
    "source_record_id": "Durable source identifier, nullable only by contract",
    "title": "Normalized source title",
    "text": "Meaning-preserving document body",
    "created_at": "Source creation time in UTC or explicit missing value",
    "updated_at": "Source update time in UTC or explicit missing value",
    "record_type": "Declared document type",
    "acl": "Explicit nonempty list of access principals",
    "source_uri": "File and logical record provenance",
    "content_hash": "SHA-256 of normalized document text",
    "ingested_at": "Operational ingestion time, excluded from identity",
    "tenant": "Access boundary, added by this course",
    "revision_id": "Scoped document revision fingerprint, added by this course",
}


def data_dictionary():
    return dict(FIELDS)


def profile(directory):
    """Observe shapes without deciding their meaning or transforming input."""
    files = {}
    for path in sorted(Path(directory).iterdir()):
        if not path.is_file():
            continue
        fields = {}
        missing = Counter()
        present = Counter()
        counts = Counter()
        reader = c.parse.READERS.get(path.suffix.lower())
        if reader is None:
            items = [{"kind": "file_error"}]
        else:
            items = reader(path)
        try:
            for item in items:
                counts[item["kind"]] += 1
                if item["kind"] != "record":
                    continue
                for name, value in item["data"].items():
                    present[name] += 1
                    fields.setdefault(name, set()).add(type(value).__name__)
                    if value is None or value == "":
                        missing[name] += 1
        except OSError:
            counts["file_error"] += 1
        for name in fields:
            missing[name] += counts["record"] - present[name]
        files[path.name] = {
            "extension": path.suffix.lower(),
            "counts": dict(counts),
            "fields": {name: sorted(types) for name, types in sorted(fields.items())},
            "missing": {
                name: count for name, count in sorted(missing.items()) if count
            },
        }
    return files


def review_contract(contract):
    """Return open policy questions. Never infer an ACL or timezone from samples."""
    issues = []
    sources = contract.get("sources", {})
    if (
        not isinstance(contract.get("pipeline_version"), str)
        or not contract["pipeline_version"].strip()
    ):
        issues.append("Pipeline version is required")
    if not sources:
        issues.append("No source contracts declared")
    for name, source in sorted(sources.items()):
        mapping = source.get("fields", {})
        defaults = source.get("defaults", {})
        for field in ("title", "text", "tenant", "acl"):
            if not mapping.get(field) and field not in defaults:
                issues.append(f"{name}: no explicit {field} mapping or default")
        if "acl" in defaults and (
            not isinstance(defaults["acl"], list) or not defaults["acl"]
        ):
            issues.append(f"{name}: ACL default must explicitly name access principals")
        aliases = [alias for names in mapping.values() for alias in names]
        if len(set(aliases)) != len(aliases):
            issues.append(f"{name}: one alias maps to multiple canonical fields")
        if source.get("acl_format") not in {"list", "separated"}:
            issues.append(f"{name}: unknown ACL encoding")
        if source.get("acl_format") == "separated" and (
            not isinstance(source.get("acl_separator"), str)
            or not source["acl_separator"]
        ):
            issues.append(f"{name}: ACL separator must be nonempty")
        if source.get("timezone") is not None:
            try:
                ZoneInfo(source["timezone"])
            except (ZoneInfoNotFoundError, TypeError, ValueError):
                issues.append(f"{name}: unknown timezone")
        if not {"title", "text", "tenant", "acl"}.issubset(source.get("required", [])):
            issues.append(f"{name}: required content/access fields are incomplete")
        if not isinstance(source.get("ignore", []), list):
            issues.append(f"{name}: ignored fields must be explicit")
        if source.get("unknown_fields") != "quarantine":
            issues.append(f"{name}: unknown-field policy is not declared")
        if source.get("missing_id") not in {"reject", "content_fallback"}:
            issues.append(f"{name}: missing-ID policy is not declared")
        if source.get(
            "missing_id"
        ) == "reject" and "source_record_id" not in source.get("required", []):
            issues.append(f"{name}: missing-ID rejection needs a required identifier")
    for filename, source in contract.get("files", {}).items():
        if source not in sources:
            issues.append(f"{filename}: unknown source contract")
    return issues
