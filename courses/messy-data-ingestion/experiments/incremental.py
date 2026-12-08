"""Optional revision-index intent for one explicit complete access scope.

This emits intent only. It does not connect to an index or apply deletions.
"""

from pathlib import Path
from crash_course_tools import load_module

c = load_module(Path(__file__).resolve().parents[1] / "support.py")


def revision_manifest(before, after, *, scope, complete_snapshot=False):
    def index(rows):
        result = {}
        for row in rows:
            actual = (*c.identity.scope(row), row["source_system"])
            if actual != scope:
                raise ValueError(
                    "A manifest must describe one explicitly declared access/source scope"
                )
            key = row["revision_id"]
            if key in result:
                raise ValueError(
                    "Manifest input must contain canonical unique revisions"
                )
            result[key] = {
                name: value for name, value in row.items() if name != "ingested_at"
            }
        return result

    old, new = index(before), index(after)
    upsert = sorted(key for key in new if key not in old or new[key] != old[key])
    delete = sorted(set(old) - set(new)) if complete_snapshot is True else []
    return {
        "scope": {"tenant": scope[0], "acl": list(scope[1]), "source_system": scope[2]},
        "complete_snapshot": complete_snapshot is True,
        "upsert_revisions": upsert,
        "delete_revisions": delete,
    }
