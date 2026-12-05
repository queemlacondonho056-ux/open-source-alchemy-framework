# Long-running runtime (v1.1)

The 1.0 package demonstrated the contract with a one-process, in-memory mock.
Version 1.1 adds optional ports and reference policies for applications that
need to survive restarts and run for weeks.

Nothing here prescribes a database, a model provider, a social platform, or a
particular character. The public package still ships no character content.

## Ports

`oaf.ports` defines three structural interfaces:

| Port | Responsibility |
| --- | --- |
| `SessionStore` | ordered turns, per-session isolation, rolling summary, compaction |
| `EventStore` | append-only events, replay, idempotency |
| `MemoryStore` | remember, recall, mark-used, supersede, archive |

They are `typing.Protocol` classes: a developer can implement them with SQLite,
a document database, or another service without inheriting from this package.

## Reference stores

`oaf.persistence` contains small dependency-free implementations:

- `JsonSessionStore` — one JSON document per session with a rolling summary.
- `JsonlEventStore` — append-only JSONL with event-id deduplication.
- `JsonMemoryStore` — JSON memory with lexical recall and lifecycle fields.

These are reference implementations for development and tests, not production
databases. They are single-process oriented. If more than one process writes,
use a real transactional store.

## Context policy

`oaf.context.ContextPolicy` defines history turns, compaction thresholds, and
summary budgets. `ContextAssembler` connects it to a `SessionStore`:

```python
from oaf import ContextAssembler, ContextPolicy, JsonSessionStore

sessions = JsonSessionStore("./runtime-state")
assembler = ContextAssembler(
    sessions,
    ContextPolicy(history_turns=12, keep_recent_turns=6,
                  compact_after_chars=12000),
    summarizer=my_summarizer,
)

messages = assembler.build(session_id, user_text, system_prompt)
```

`my_summarizer` is application-provided. The framework does not call a model
on its own.

## Policies

`oaf.policies` provides pure decision objects:

- `ProactivePolicy` — quiet hours, cooldown, daily limit, recent-user window,
  score threshold. It returns a decision; it does not send a message.
- `AutonomyPolicy` — scores `WishCandidate` items and returns whether one may
  activate, subject to active limits and an activation interval.
- `OutboundPolicy` — approval and AI-disclosure checks for public or proactive
  output. Platform adapters remain responsible for consent and transport.
- `ContinuityAnchor` — optional hash of supplied identity sources. Runtime
  state is not included unless the caller explicitly includes it.

## Migration

`oaf.migrations.STATE_SCHEMA_VERSION` is the reference-store schema version.
`migrate_document()` is additive and preserves unknown fields. Stores call it
on load, so a file written by 1.0 can be opened by 1.1.

## Protocol compatibility

The event protocol remains `0.1`; the new fields on `MemoryRecord`,
`WishRecord`, and `ContextBundle` are optional defaults. Existing 1.0 code
continues to construct and read these objects.
