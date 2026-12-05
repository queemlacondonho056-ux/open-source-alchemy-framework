"""Minimal persistent-runtime example.

Run from the repository root:

    python -m examples.persistent_runtime.run
"""

from __future__ import annotations

import tempfile
from pathlib import Path

from oaf import ContextAssembler, ContextPolicy, Event, JsonSessionStore, JsonlEventStore


def main() -> None:
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        sessions = JsonSessionStore(root / "state")
        events = JsonlEventStore(root / "state" / "events.jsonl")

        sessions.append("demo", "user", "hello")
        sessions.append("demo", "assistant", "hello from the mock runtime")
        sessions.set_summary("demo", "The user greeted the character.")

        event = Event(event_type="demo.message", session_id="demo",
                      payload={"text": "hello"})
        events.append(event)
        events.append(event)  # idempotent: the second append is ignored

        messages = ContextAssembler(
            sessions,
            ContextPolicy(history_turns=4, keep_recent_turns=2),
        ).build("demo", "what happened before?", "You are a blank test character.")
        print("stored_events=", len(events.replay()))
        print("turns=", len(sessions.load("demo")))
        print("messages=", messages[-1])


if __name__ == "__main__":
    main()
