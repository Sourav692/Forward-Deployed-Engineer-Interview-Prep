"""Normalize parsed records into the canonical schema, or explain why they cannot be.

``canonicalize`` takes one I02 ``record`` item and one source contract. It returns
``{"record": dict | None, "issues": list}``. A record with any issue is not
returned: the pipeline quarantines it with every issue as a reason.
"""

from datetime import datetime, timezone
import re
import unicodedata
from zoneinfo import ZoneInfo

CANONICAL = (
    "source_record_id",
    "title",
    "text",
    "created_at",
    "updated_at",
    "record_type",
    "tenant",
    "acl",
)
TIMESTAMPS = ("created_at", "updated_at")
SLASH_DATE = re.compile(r"^\d{1,2}/\d{1,2}/\d{2,4}")


class TimestampError(ValueError):
    def __init__(self, code, value):
        super().__init__(f"{code}: {value!r}")
        self.code = code


def normalize_text(value):
    """Independent task. This is the source fragment, adapted literally.

    It writes a two-character backslash-n separator and strips indentation.
    """
    if not value:
        return ""
    value = unicodedata.normalize("NFC", value)
    value = value.replace("\\r\\n", "\\n").replace("\\r", "\\n")
    return "\\n".join(line.strip() for line in value.splitlines()).strip()


def _utc(moment):
    return moment.astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def _localize(naive, zone_name, value):
    zone = ZoneInfo(zone_name)
    early, late = naive.replace(tzinfo=zone, fold=0), naive.replace(tzinfo=zone, fold=1)
    # A time skipped by a clock change does not survive a round trip through UTC.
    if early.astimezone(timezone.utc).astimezone(zone).replace(tzinfo=None) != naive:
        raise TimestampError("nonexistent_local_time", value)
    # A repeated time has two valid offsets. Check this after the gap case.
    if early.utcoffset() != late.utcoffset():
        raise TimestampError("ambiguous_local_time", value)
    return early


def parse_timestamp(value, *, zone=None, formats=()):
    """Independent task: declared zones, explicit formats and ambiguity errors.

    This starter guesses UTC for naive values and lets fromisoformat decide the rest.
    """
    if value is None or (isinstance(value, str) and not value.strip()):
        return None
    moment = datetime.fromisoformat(value.strip().replace("Z", "+00:00"))
    if moment.tzinfo is None:
        moment = moment.replace(tzinfo=timezone.utc)
    return _utc(moment)


def _present(value):
    return value is not None and not (isinstance(value, str) and not value.strip())


def canonicalize(item, contract):
    data = item["data"]
    issues = []
    aliases = {
        alias: field for field, names in contract["fields"].items() for alias in names
    }
    # Independent task: report fields the contract does not declare (schema drift).
    record = {"source_system": contract["source_system"]}
    for field in CANONICAL:
        values = [
            (alias, data[alias])
            for alias in contract["fields"].get(field, [])
            if _present(data.get(alias))
        ]
        distinct = {repr(value) for _, value in values}
        if len(distinct) > 1:
            issues.append(
                {
                    "code": "alias_conflict",
                    "field": field,
                    "aliases": [alias for alias, _ in values],
                }
            )
            record[field] = None
            continue
        if values:
            record[field] = values[0][1]
        elif field in contract.get("defaults", {}):
            record[field] = contract["defaults"][field]
        else:
            record[field] = None
    acl = record["acl"]
    if acl is not None:
        if contract["acl_format"] == "separated" and isinstance(acl, str):
            acl = [part.strip() for part in acl.split(contract["acl_separator"])]
        if isinstance(acl, str):
            acl = [
                acl
            ]  # Independent task: a changed type must be reported, not coerced.
        record["acl"] = sorted(set(acl)) if acl else None
    for field in ("source_record_id", "title", "text", "tenant", "record_type"):
        if record[field] is not None and not isinstance(record[field], str):
            issues.append(
                {"code": "type_changed", "field": field, "expected": "string"}
            )
    record["text"] = (
        normalize_text(record["text"])
        if isinstance(record["text"], str)
        else record["text"]
    )
    if isinstance(record["title"], str):
        record["title"] = unicodedata.normalize("NFC", record["title"]).strip()
    record["source_timestamps"] = {}
    for field in TIMESTAMPS:
        original = record[field]
        record["source_timestamps"][field] = original
        try:
            record[field] = parse_timestamp(
                original,
                zone=contract.get("timezone"),
                formats=contract.get("date_formats", ()),
            )
        except TimestampError as exc:
            issues.append({"code": exc.code, "field": field})
            record[field] = None
    for field in contract["required"]:
        if not _present(record.get(field)) and not any(
            i.get("field") == field for i in issues
        ):
            issues.append({"code": "missing_required", "field": field})
    text = record["text"]
    if (
        isinstance(text, str)
        and text
        and len(re.sub(r"\s", "", text)) < contract.get("min_text_chars", 1)
    ):
        issues.append({"code": "text_too_short", "field": "text"})
    record["source_uri"] = f"{item['source_file']}#record={item['record_number']}"
    return {"record": None if issues else record, "issues": issues}
