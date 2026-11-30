"""Stateful protocol guards for playback and viseme streams.

Protocol records describe data. These small trackers validate event order
without turning a protocol dataclass into a scheduler.
"""

from __future__ import annotations

from typing import Any

from ..protocols import AudioPlaybackEvent, VisemeEvent


class ProtocolStateError(ValueError):
    """A state transition or sequence is invalid."""


PLAYBACK_TRANSITIONS: dict[str, set[str]] = {
    "queued": {"started", "stopped", "failed"},
    "started": {"paused", "completed", "stopped", "failed"},
    "paused": {"resumed", "stopped", "failed"},
    "resumed": {"paused", "completed", "stopped", "failed"},
    "completed": set(),
    "stopped": set(),
    "failed": set(),
}


class AudioPlaybackTracker:
    """Validate one playback stream per playback_id.

    A new playback must start with queued. Terminal states never reopen;
    create a new playback_id for a new playback.
    """

    def __init__(self) -> None:
        self._states: dict[str, dict[str, Any]] = {}

    def apply(self, event: AudioPlaybackEvent) -> dict[str, Any]:
        record = self._states.get(event.playback_id)
        if record is None:
            if event.state != "queued":
                raise ProtocolStateError(
                    f"playback {event.playback_id} must start at queued")
            self._states[event.playback_id] = {
                "state": event.state,
                "timestamp_ms": event.timestamp_ms,
                "speech_id": event.speech_id,
                "session_id": event.session_id,
            }
            return {"ok": True, "duplicate": False, "state": event.state}

        if event.timestamp_ms < int(record["timestamp_ms"]):
            raise ProtocolStateError("playback event is older than the last event")
        if record["speech_id"] and event.speech_id and record["speech_id"] != event.speech_id:
            raise ProtocolStateError("playback speech_id mismatch")
        if record["session_id"] and event.session_id and record["session_id"] != event.session_id:
            raise ProtocolStateError("playback session_id mismatch")

        current = str(record["state"])
        if event.state == current:
            return {"ok": True, "duplicate": True, "state": current}
        if event.state not in PLAYBACK_TRANSITIONS[current]:
            raise ProtocolStateError(
                f"illegal playback transition: {current} -> {event.state}")

        record.update({
            "state": event.state,
            "timestamp_ms": event.timestamp_ms,
        })
        return {"ok": True, "duplicate": False, "state": event.state}

    def state_of(self, playback_id: str) -> str | None:
        record = self._states.get(playback_id)
        return str(record["state"]) if record else None

    def snapshot(self) -> dict[str, str]:
        return {key: str(value["state"]) for key, value in self._states.items()}


class VisemeSequenceTracker:
    """Enforce per-session/per-speech nondecreasing sequence ordering."""

    def __init__(self) -> None:
        self._last: dict[tuple[str, str], tuple[int, str]] = {}

    def apply(self, event: VisemeEvent) -> dict[str, Any]:
        key = (event.session_id, event.speech_id)
        current = self._last.get(key)
        if current is None:
            self._last[key] = (event.sequence, event.viseme_id)
            return {"ok": True, "duplicate": False, "sequence": event.sequence}

        last_sequence, last_viseme = current
        if event.sequence < last_sequence:
            raise ProtocolStateError(
                f"viseme sequence moved backwards: {event.sequence} < {last_sequence}")
        if event.sequence == last_sequence:
            if event.viseme_id == last_viseme:
                return {"ok": True, "duplicate": True, "sequence": event.sequence}
            raise ProtocolStateError(
                "duplicate viseme sequence with a different viseme_id")

        self._last[key] = (event.sequence, event.viseme_id)
        return {"ok": True, "duplicate": False, "sequence": event.sequence}

    def last_sequence(self, session_id: str, speech_id: str) -> int | None:
        current = self._last.get((session_id, speech_id))
        return current[0] if current else None
