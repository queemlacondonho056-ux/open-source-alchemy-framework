"""Generic context assembly and compaction policy.

The policy is storage-agnostic. Wire it to any implementation of
``oaf.ports.SessionStore``; the JSON store is only a development default.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from .ports import SessionStore


@dataclass(frozen=True, slots=True)
class ContextPolicy:
    history_turns: int = 12
    keep_recent_turns: int = 6
    compact_after_chars: int = 12000
    summary_chars: int = 4000
    channel_context_items: int = 3

    def __post_init__(self) -> None:
        if self.history_turns < 1 or self.keep_recent_turns < 1:
            raise ValueError("history_turns and keep_recent_turns must be positive")
        if self.keep_recent_turns > self.history_turns:
            raise ValueError("keep_recent_turns must not exceed history_turns")
        if self.compact_after_chars < 1 or self.summary_chars < 1:
            raise ValueError("context budgets must be positive")
        if self.channel_context_items < 0:
            raise ValueError("channel_context_items must be >= 0")

    def recent(self, rows: list[dict[str, Any]]) -> list[dict[str, Any]]:
        keep = self.history_turns * 2
        return [
            {"role": row.get("role", "user"), "content": str(row.get("content", ""))}
            for row in rows[-keep:]
        ]

    def should_compact(self, rows: list[dict[str, Any]]) -> bool:
        total = sum(len(str(row.get("content", ""))) for row in rows)
        return len(rows) > self.keep_recent_turns * 2 and total > self.compact_after_chars


class ContextAssembler:
    """Build a model message list from a session store and policy."""

    def __init__(self, sessions: SessionStore, policy: ContextPolicy | None = None,
                 summarizer: Any = None) -> None:
        self.sessions = sessions
        self.policy = policy or ContextPolicy()
        self.summarizer = summarizer

    def build(self, session_id: str, user_text: str, system_prompt: str = "") -> list[dict[str, Any]]:
        rows = self.sessions.load(session_id)
        if self.policy.should_compact(rows):
            self.sessions.compact(
                session_id,
                keep_recent=self.policy.keep_recent_turns,
                max_chars=self.policy.compact_after_chars,
                summarizer=self.summarizer,
            )
            rows = self.sessions.load(session_id)
        messages: list[dict[str, Any]] = []
        prompt = system_prompt
        summary = self.sessions.summary(session_id)
        if summary:
            summary = summary[: self.policy.summary_chars]
            prompt = (prompt + "\n\nEarlier conversation summary:\n" + summary).strip()
        if prompt:
            messages.append({"role": "system", "content": prompt})
        messages.extend(self.policy.recent(rows))
        messages.append({"role": "user", "content": user_text})
        return messages
