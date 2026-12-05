"""File-backed reference stores for developers who need persistence now.

These implementations are intentionally small and dependency-free. They are
not production databases: use one process per store, call ``flush``/reopen for
multi-process use, and replace them with a real store when needed.
"""

from __future__ import annotations

import hashlib
import json
import math
import os
import re
import threading
from dataclasses import fields
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Callable

from .migrations import migrate_document
from .protocols import Event, MemoryRecord

_SAFE = re.compile(r"[^A-Za-z0-9_.-]+")
_CJK = re.compile(r"[\u4e00-\u9fff]")
_WORD = re.compile(r"[A-Za-z0-9_]{2,}")


def _now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="milliseconds")


def _safe_name(value: str) -> str:
    cleaned = _SAFE.sub("_", value).strip("._")
    if cleaned and cleaned == value:
        return cleaned
    digest = hashlib.sha256(value.encode("utf-8")).hexdigest()[:12]
    return f"{(cleaned or 'session')[:60]}-{digest}"


def _atomic_json(path: Path, data: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(path.suffix + ".tmp")
    tmp.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n",
                   encoding="utf-8")
    os.replace(tmp, path)


def _load_json(path: Path, kind: str, default: dict[str, Any]) -> dict[str, Any]:
    if not path.exists():
        return default
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return default
    if not isinstance(data, dict):
        return default
    return migrate_document(kind, data)


def _tokens(text: str) -> list[str]:
    value = (text or "").lower()
    terms = [item for item in re.split(r"[\s,，。;；:：!?！？()（）\[\]【】]+", value)
             if item]
    # CJK bigrams improve recall without a tokenizer dependency.
    for run in re.findall(r"[\u4e00-\u9fff]{2,}", value):
        terms.extend(run[i:i + 2] for i in range(len(run) - 1))
    return list(dict.fromkeys(terms))


def _age_days(value: str) -> float:
    try:
        then = datetime.fromisoformat(str(value))
    except (TypeError, ValueError):
        return 0.0
    now = datetime.now(timezone.utc)
    if then.tzinfo is None:
        then = then.replace(tzinfo=timezone.utc)
    return max(0.0, (now - then).total_seconds() / 86400.0)


class JsonSessionStore:
    """One JSON document per session, with a rolling summary."""

    def __init__(self, root: str | Path) -> None:
        self.root = Path(root)
        self.dir = self.root / "sessions"
        self.dir.mkdir(parents=True, exist_ok=True)
        self._lock = threading.RLock()

    def _path(self, session_id: str) -> Path:
        if not session_id:
            raise ValueError("session_id must not be empty")
        return self.dir / f"{_safe_name(session_id)}.json"

    def _read(self, session_id: str) -> dict[str, Any]:
        path = self._path(session_id)
        data = _load_json(path, "session", {
            "schema_version": 2, "session_id": session_id,
            "rows": [], "summary": "", "updated_at": "",
        })
        data["session_id"] = session_id
        return data

    def load(self, session_id: str) -> list[dict[str, Any]]:
        with self._lock:
            return list(self._read(session_id)["rows"])

    def append(self, session_id: str, role: str, content: str,
               metadata: dict[str, Any] | None = None) -> dict[str, Any]:
        if not isinstance(role, str) or not role.strip():
            raise ValueError("role must be a non-empty string")
        if not isinstance(content, str) or not content.strip():
            raise ValueError("content must be a non-empty string")
        row = {"role": role, "content": content, "ts": _now(),
               "metadata": metadata if isinstance(metadata, dict) else {}}
        with self._lock:
            data = self._read(session_id)
            data["rows"].append(row)
            data["updated_at"] = row["ts"]
            _atomic_json(self._path(session_id), data)
        return dict(row)

    def reset(self, session_id: str) -> None:
        with self._lock:
            data = self._read(session_id)
            data["rows"] = []
            data["summary"] = ""
            data["updated_at"] = _now()
            _atomic_json(self._path(session_id), data)

    def summary(self, session_id: str) -> str:
        with self._lock:
            return str(self._read(session_id).get("summary") or "")

    def set_summary(self, session_id: str, summary: str) -> None:
        if not isinstance(summary, str):
            raise ValueError("summary must be a string")
        with self._lock:
            data = self._read(session_id)
            data["summary"] = summary
            data["updated_at"] = _now()
            _atomic_json(self._path(session_id), data)

    def compact(self, session_id: str, *, keep_recent: int = 6,
                max_chars: int = 12000,
                summarizer: Callable[[list[dict[str, Any]]], str] | None = None) -> dict[str, Any]:
        if keep_recent < 1 or max_chars < 1:
            raise ValueError("keep_recent and max_chars must be positive")
        with self._lock:
            data = self._read(session_id)
            rows = data["rows"]
            total = sum(len(str(row.get("content", ""))) for row in rows)
            keep = keep_recent * 2
            if len(rows) <= keep or total <= max_chars:
                return {"compacted": False, "rows": len(rows), "chars": total}
            older, recent = rows[:-keep], rows[-keep:]
            if summarizer is None:
                summary = "Earlier conversation omitted after context compaction."
            else:
                summary = str(summarizer(older))
            data["rows"] = recent
            data["summary"] = summary
            data["updated_at"] = _now()
            _atomic_json(self._path(session_id), data)
            return {"compacted": True, "summarized_rows": len(older),
                    "remaining_rows": len(recent), "chars": total}


class JsonlEventStore:
    """Append-only JSONL event log with idempotency checks."""

    def __init__(self, path: str | Path) -> None:
        self.path = Path(path)
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self._lock = threading.RLock()
        self._seen: set[str] = set()
        if self.path.exists():
            for line in self.path.read_text(encoding="utf-8").splitlines():
                try:
                    item = json.loads(line)
                except json.JSONDecodeError:
                    continue
                if isinstance(item, dict) and item.get("event_id"):
                    self._seen.add(str(item["event_id"]))

    def append(self, event: Event) -> bool:
        if not isinstance(event, Event):
            raise TypeError("event must be an Event")
        with self._lock:
            if event.event_id in self._seen:
                return False
            self.path.parent.mkdir(parents=True, exist_ok=True)
            with self.path.open("a", encoding="utf-8") as fh:
                fh.write(json.dumps(event.to_dict(), ensure_ascii=False) + "\n")
            self._seen.add(event.event_id)
            return True

    def replay(self, *, session_id: str | None = None,
               limit: int | None = None) -> list[Event]:
        if limit is not None and limit < 1:
            raise ValueError("limit must be positive when supplied")
        events: list[Event] = []
        if not self.path.exists():
            return events
        for line in self.path.read_text(encoding="utf-8").splitlines():
            try:
                item = json.loads(line)
                event = Event(**item)
            except (json.JSONDecodeError, TypeError, ValueError):
                continue
            if session_id and event.session_id != session_id:
                continue
            events.append(event)
        return events[-limit:] if limit else events

    def has(self, event_id: str) -> bool:
        with self._lock:
            return event_id in self._seen


class JsonMemoryStore:
    """JSON-backed memory with lexical recall and lifecycle operations."""

    def __init__(self, path: str | Path) -> None:
        self.path = Path(path)
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self._lock = threading.RLock()

    def _read(self) -> dict[str, Any]:
        return _load_json(self.path, "memory", {
            "schema_version": 2, "records": [], "updated_at": "",
        })

    def _write(self, data: dict[str, Any]) -> None:
        data["schema_version"] = 2
        data["updated_at"] = _now()
        _atomic_json(self.path, data)

    @staticmethod
    def _record(row: dict[str, Any]) -> MemoryRecord:
        allowed = {item.name for item in fields(MemoryRecord)}
        return MemoryRecord(**{key: value for key, value in row.items()
                               if key in allowed})

    def remember(self, text: str, *, tags: list[str] | None = None,
                 importance: float = 0.5, confidence: float = 0.5,
                 source: str = "developer") -> MemoryRecord:
        record = MemoryRecord(
            text=str(text).strip(), tags=list(tags or []),
            importance=max(0.0, min(1.0, float(importance))),
            confidence=max(0.0, min(1.0, float(confidence))),
            source=str(source),
        )
        with self._lock:
            data = self._read()
            data["records"].append(record.to_dict())
            self._write(data)
        return record

    def recall(self, query: str, limit: int = 5) -> list[MemoryRecord]:
        if limit < 1:
            return []
        terms = _tokens(query)
        scored: list[tuple[float, MemoryRecord]] = []
        with self._lock:
            rows = self._read()["records"]
        for row in rows:
            try:
                record = self._record(row)
            except (TypeError, ValueError):
                continue
            if record.status != "active":
                continue
            haystack = (record.text + " " + " ".join(record.tags)).lower()
            matches = sum(1 for term in terms if term in haystack)
            if terms and matches == 0:
                continue
            age = _age_days(record.created_at)
            recency = math.exp(-age / 30.0)
            score = (matches * 0.55 + record.importance * 0.2
                     + record.confidence * 0.15 + recency * 0.1
                     + min(record.use_count, 20) * 0.005)
            scored.append((score, record))
        scored.sort(key=lambda pair: pair[0], reverse=True)
        return [record for _, record in scored[:limit]]

    def mark_used(self, memory_id: str) -> bool:
        with self._lock:
            data = self._read()
            for row in data["records"]:
                if row.get("memory_id") == memory_id:
                    row["last_used_at"] = _now()
                    row["use_count"] = int(row.get("use_count", 0)) + 1
                    self._write(data)
                    return True
        return False

    def supersede(self, old_id: str, new_id_value: str) -> bool:
        with self._lock:
            data = self._read()
            found = False
            for row in data["records"]:
                if row.get("memory_id") == old_id:
                    row["status"] = "superseded"
                    row["superseded_by"] = new_id_value
                    found = True
            if found:
                self._write(data)
            return found

    def archive(self, memory_id: str) -> bool:
        with self._lock:
            data = self._read()
            for row in data["records"]:
                if row.get("memory_id") == memory_id:
                    row["status"] = "archived"
                    self._write(data)
                    return True
        return False

    def all(self) -> list[MemoryRecord]:
        with self._lock:
            rows = self._read()["records"]
        result = []
        for row in rows:
            try:
                result.append(self._record(row))
            except (TypeError, ValueError):
                continue
        return result

    def status(self) -> dict[str, Any]:
        with self._lock:
            rows = self._read()["records"]
        return {"state": "ready", "records": len(rows),
                "active": sum(1 for row in rows if row.get("status") == "active")}
