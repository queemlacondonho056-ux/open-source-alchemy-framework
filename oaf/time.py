"""Canonical timestamps for the public framework.

One rule for the whole framework: a timestamp is an RFC 3339 string with an
explicit offset. The canonical form is UTC with millisecond precision, e.g.
``2026-12-13T00:34:50.123+00:00``. Naive timestamps are never stored.

Importers at an environment boundary may receive local time without an offset;
they must call :func:`normalize_timestamp` before constructing an ``Event``.
"""
from __future__ import annotations

from datetime import datetime, timezone
from typing import Any

UTC = timezone.utc


def utcnow() -> str:
    """Return the canonical clock value for a new event."""
    return datetime.now(UTC).isoformat(timespec="milliseconds")


def parse_timestamp(value: Any) -> datetime:
    """Parse an RFC 3339 string or epoch seconds/milliseconds into aware UTC.

    A value without an offset is interpreted as UTC at the boundary. Callers
    should still normalize it with :func:`normalize_timestamp` before storage.
    """
    if isinstance(value, datetime):
        parsed = value
    elif isinstance(value, (int, float)):
        seconds = float(value)
        if seconds > 1e11:  # milliseconds
            seconds /= 1000.0
        parsed = datetime.fromtimestamp(seconds, tz=UTC)
    elif isinstance(value, str):
        text = value.strip()
        if not text:
            raise ValueError("timestamp must not be empty")
        try:
            parsed = datetime.fromisoformat(text.replace("Z", "+00:00"))
        except ValueError as exc:
            raise ValueError(f"invalid timestamp: {value!r}") from exc
    else:
        raise TypeError("timestamp must be a string, datetime, or epoch number")
    if parsed.tzinfo is None:
        parsed = parsed.replace(tzinfo=UTC)
    return parsed.astimezone(UTC)


def normalize_timestamp(value: Any) -> str:
    """Canonicalize any accepted timestamp to UTC milliseconds with offset."""
    return parse_timestamp(value).isoformat(timespec="milliseconds")


def timestamp_key(value: Any) -> float:
    """Sort by real time, never by the ISO string representation."""
    return parse_timestamp(value).timestamp()


def is_aware(value: str) -> bool:
    """Whether a stored timestamp carries an explicit offset."""
    if not isinstance(value, str) or not value.strip():
        return False
    try:
        return datetime.fromisoformat(value.strip().replace("Z", "+00:00")).tzinfo is not None
    except ValueError:
        return False
