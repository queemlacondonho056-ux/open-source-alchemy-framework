"""Small schema migration helpers for optional reference stores."""

from __future__ import annotations

from copy import deepcopy
from typing import Any

STATE_SCHEMA_VERSION = 2

SESSION_FIELDS = ("schema_version", "session_id", "rows", "summary", "updated_at")
MEMORY_FIELDS = ("schema_version", "records", "updated_at")


def migrate_memory_record(record: dict[str, Any]) -> dict[str, Any]:
    """Fill lifecycle fields added after the first public release."""
    item = deepcopy(record)
    item.setdefault("last_used_at", "")
    item.setdefault("use_count", 0)
    item.setdefault("superseded_by", "")
    return item


def migrate_document(kind: str, document: dict[str, Any]) -> dict[str, Any]:
    """Return a normalized document for a known store kind.

    Unknown fields are preserved. Migration is intentionally additive so old
    files remain readable by newer reference implementations.
    """
    if not isinstance(document, dict):
        raise ValueError("document must be an object")
    data = deepcopy(document)
    version = int(data.get("schema_version", 1))
    if version < 1:
        raise ValueError("schema_version must be >= 1")

    if kind == "session":
        data.setdefault("session_id", "")
        rows = data.get("rows") or []
        if not isinstance(rows, list):
            raise ValueError("session rows must be a list")
        data["rows"] = [row for row in rows if isinstance(row, dict)]
        data.setdefault("summary", "")
        if not isinstance(data["summary"], str):
            raise ValueError("session summary must be a string")
        data.setdefault("updated_at", "")
    elif kind == "memory":
        records = data.get("records") or []
        if not isinstance(records, list):
            raise ValueError("memory records must be a list")
        data["records"] = [migrate_memory_record(row)
                           for row in records if isinstance(row, dict)]
        data.setdefault("updated_at", "")
    else:
        raise ValueError(f"unknown store kind: {kind}")

    data["schema_version"] = STATE_SCHEMA_VERSION
    return data
