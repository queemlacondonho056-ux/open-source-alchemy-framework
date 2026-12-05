"""Persistence ports for long-running character runtimes.

These are structural protocols, not implementations. A developer can back them
with a database, a document store, or the JSON/JSONL reference stores in
``oaf.persistence``. The core deliberately does not choose a storage engine.
"""

from __future__ import annotations

from typing import Any, Protocol, runtime_checkable

from .protocols import Event, MemoryRecord


@runtime_checkable
class SessionStore(Protocol):
    """Session history and rolling summaries."""

    def load(self, session_id: str) -> list[dict[str, Any]]:
        """Return ordered rows: role, content, ts, metadata."""

    def append(self, session_id: str, role: str, content: str,
               metadata: dict[str, Any] | None = None) -> dict[str, Any]:
        """Append one turn and return the stored row."""

    def reset(self, session_id: str) -> None:
        """Clear one session without touching other sessions."""

    def summary(self, session_id: str) -> str:
        """Return the stored rolling summary, or an empty string."""

    def set_summary(self, session_id: str, summary: str) -> None:
        """Replace the rolling summary."""

    def compact(self, session_id: str, *, keep_recent: int = 6,
                max_chars: int = 12000, summarizer: Any = None) -> dict[str, Any]:
        """Summarize older rows when the session exceeds the budget."""


@runtime_checkable
class EventStore(Protocol):
    """Append-only event log with bounded replay and idempotency."""

    def append(self, event: Event) -> bool:
        """Persist a new event; return False if its id was already stored."""

    def replay(self, *, session_id: str | None = None,
               limit: int | None = None) -> list[Event]:
        """Replay stored events, optionally filtered and bounded."""

    def has(self, event_id: str) -> bool:
        """Return whether an event id is already stored."""


@runtime_checkable
class MemoryStore(Protocol):
    """Recallable memory with lifecycle operations."""

    def remember(self, text: str, *, tags: list[str] | None = None,
                 importance: float = 0.5, confidence: float = 0.5,
                 source: str = "developer") -> MemoryRecord:
        """Store a memory record."""

    def recall(self, query: str, limit: int = 5) -> list[MemoryRecord]:
        """Return active records ranked for the query."""

    def mark_used(self, memory_id: str) -> bool:
        """Record retrieval/use for recency and frequency scoring."""

    def supersede(self, old_id: str, new_id: str) -> bool:
        """Mark an older record replaced by a newer one."""

    def archive(self, memory_id: str) -> bool:
        """Archive a record without deleting its text."""

    def all(self) -> list[MemoryRecord]:
        """Return all records, including archived/superseded ones."""
