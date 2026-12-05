# Interfaces

This document defines the public contracts. The JSON Schemas under `protocols/` are the machine-readable version.

## 1. Event

```json
{
  "event_id": "evt_...",
  "source": "local-chat",
  "target": "soul",
  "timestamp": "2026-01-01T00:00:00.000Z",
  "session_id": "local",
  "event_type": "environment.message",
  "payload": {"text": "hello"},
  "status": "pending",
  "error": "",
  "protocol_version": "0.1",
  "metadata": {}
}
```

Rules:

- `event_id` is mandatory and is the idempotency key.
- A receiver must not dispatch the same `event_id` twice.
- `status` moves through `pending → processing → processed|failed`; `duplicate` is returned to the caller without redispatch.
- Unknown top-level fields are rejected. Extension data belongs in `metadata`.
- A breaking change increments `protocol_version`.

Recommended event types:

```text
environment.message
environment.action_result
internal.tick
internal.feedback
system.start
system.stop
```

Event types are open strings, but adapters should document their own.

## 2. State snapshot

`StateSnapshot` is a read-only view:

```json
{
  "state": "running",
  "version": 3,
  "timestamp": "2026-01-01T00:00:00.000Z",
  "modules": [
    {"module_id": "personality", "capabilities": ["personality"], "detail": {"state": "ready"}}
  ],
  "errors": [],
  "metadata": {}
}
```

The version increases on each snapshot; it is not a distributed consensus version.

## 3. Memory record

```json
{
  "memory_id": "mem_...",
  "text": "a fact supplied by the developer",
  "tags": ["example"],
  "importance": 0.5,
  "confidence": 0.5,
  "source": "developer",
  "status": "active",
  "created_at": "2026-01-01T00:00:00.000Z",
  "metadata": {}
}
```

The public framework does not implement persistence, embedding search, forgetting or consolidation. Those are module concerns.

## 4. Wish record

```json
{
  "wish_id": "wish_...",
  "title": "a developer-defined goal",
  "category": "general",
  "priority": 0.5,
  "urgency": 0.5,
  "progress": 0.0,
  "status": "active",
  "source": "developer",
  "plan": [],
  "metadata": {}
}
```

The public framework does not implement wish generation, daily gates or competition policy. Those are module concerns.

## 5. Expression intent

```json
{
  "text": "a response",
  "emotion": "neutral",
  "actions": ["wave"],
  "voice": "",
  "session_id": "local",
  "metadata": {}
}
```

A carrier may support only text. Unsupported fields must be ignored, not invented.

## 6. Action request and safety

```json
{
  "request_id": "act_...",
  "action_type": "move",
  "target": "base",
  "payload": {},
  "safety_level": "normal",
  "approved": false,
  "metadata": {}
}
```

Safety checks use `SafetyPolicy`:

```text
allowed_actions
denied_actions
require_approval
default_allow
```

`check()` returns `(allowed, requires_approval, reason)`.

The public default denies unknown actions. A domain adapter may supply a stricter policy.

## 7. Module contract

```python
class Module:
    module_id: str
    capabilities: tuple[str, ...]

    def on_start(self, core): ...
    def on_stop(self, core): ...
    def accepts_event(self, event) -> bool: ...
    def on_event(self, core, event): ...
    def contribute_context(self, core, session_id, user_text) -> dict: ...
    def tick(self, core): ...
    def status(self) -> dict: ...
```

Required for registration:

- unique non-empty `module_id`;
- callable `on_start`, `on_stop`, `on_event`, `contribute_context`, `status`.

`on_event` may return:

- `None`;
- `ExpressionIntent`;
- `ActionRequest`;
- a dict;
- a list of the above.

A module exception is recorded as an error. Other modules continue.

## 8. SoulCore contract

```python
init() -> None
start() -> None
tick() -> StateSnapshot
shutdown() -> None
register_module(module) -> None
receive_event(event) -> EventResult
build_context(session_id, user_text) -> ContextBundle
deliver(intent) -> DeliveryReceipt
status() -> StateSnapshot
```

Lifecycle constraints:

| Operation | Allowed states |
|---|---|
| `init` | created, initialized |
| `start` | created, initialized |
| `tick` | running |
| `receive_event` | running |
| `build_context` | initialized, running |
| `deliver` | initialized, running |
| `register_module` | created, initialized |
| `shutdown` | any non-stopped state |

A stopped instance is not restarted implicitly. Create a new instance.

## 9. Environment adapter contract

```python
class BaseEnvironmentAdapter:
    adapter_id: str
    capabilities: tuple[str, ...]

    def start(self, core=None) -> None: ...
    def stop(self) -> None: ...
    def health(self) -> dict: ...
    def send(self, intent: ExpressionIntent) -> dict: ...
    def receive(self, event: Event) -> EventResult: ...
```

Adapters own:

- protocol translation;
- validation;
- permission and consent checks;
- rate limits;
- error mapping;
- platform-specific capabilities.

The core owns none of those.

## 10. Error model

- Registration errors raise immediately.
- Lifecycle misuse raises `RuntimeError`.
- Module context/event errors are collected in `errors` and event status.
- Delivery denial is a normal `DeliveryReceipt(delivered=False, error=...)`.
- The core does not swallow its own registration or lifecycle errors.

## 11. Async and distributed notes

The reference mock is synchronous. For async/distributed implementations:

- preserve event idempotency;
- expose an event status query;
- distinguish accepted from completed;
- use correlation ids;
- define retry, timeout and dead-letter behavior;
- do not treat “message bus delivered” as “soul processed”.

## 12. Versioning

- `protocol_version` is part of every event.
- Additive, backward-compatible fields may be introduced within `0.x` only with documentation.
- Breaking changes require a new minor/major version and a migration note.
- This version is `0.1`.

## 13. Desktop pet carrier contract

`DesktopPetAdapter` is a specialization of `BaseEnvironmentAdapter`. It is carrier-neutral and does not require Live2D, a model file, a TTS engine, or a renderer.

```python
class DesktopPetAdapter(BaseEnvironmentAdapter):
    capabilities = (
        "text", "expression", "action", "speech",
        "audio_playback", "viseme", "status", "reconnect",
    )

    def receive_text(self, text, session_id="desktop") -> EventResult: ...
    def send_text(self, text, session_id="desktop") -> dict: ...
    def send(self, intent) -> dict: ...
    def initialize(self, core=None) -> None: ...
    def start(self, core=None) -> None: ...
    def stop(self) -> None: ...
    def capability_descriptors(self) -> list[CapabilityDescriptor]: ...
    def connect(self) -> None: ...
    def disconnect(self) -> None: ...
    def reconnect(self) -> None: ...
    def status(self) -> dict: ...
```

`send()` dispatches:

| Intent | Meaning |
|---|---|
| `ExpressionIntent` | text/emotion/action presentation |
| `ActionRequest` | side-effect request, checked by `SafetyPolicy` |
| `SpeechIntent` | request speech synthesis/playback |
| `AudioPlaybackEvent` | playback state transition |
| `VisemeEvent` | carrier-neutral lip-sync cue |

The adapter owns the mapping to its renderer. The core does not know parameter names, bones or animation clips.

## 14. Speech intent

```json
{
  "speech_id": "speech_...",
  "text": "hello",
  "language": "zh-CN",
  "voice_id": "developer-defined",
  "session_id": "desktop",
  "metadata": {}
}
```

It contains no audio payload and no third-party voice model. A real TTS adapter may turn it into audio.

Runtime constraints:

- `text` must be a non-empty string;
- `speech_id` must be non-empty;
- `language` must be a string of at least two characters;
- `voice_id` and `session_id` are strings;
- `metadata` must be an object.

An empty text is rejected before an adapter sees it.

## 15. Audio playback event

```json
{
  "playback_id": "play_...",
  "speech_id": "speech_...",
  "session_id": "desktop",
  "state": "started",
  "timestamp_ms": 0,
  "error": "",
  "metadata": {}
}
```

Allowed states:

```text
queued
started
paused
resumed
completed
stopped
failed
```

State transitions are enforced by `AudioPlaybackTracker`:

```text
queued   -> started | stopped | failed
started  -> paused | completed | stopped | failed
paused   -> resumed | stopped | failed
resumed  -> paused | completed | stopped | failed
completed/stopped/failed -> no further transition
```

Rules:

- a new playback must start with `queued`;
- terminal states never reopen;
- a new playback requires a new `playback_id`;
- duplicate identical state events are idempotent;
- older `timestamp_ms` is rejected;
- mismatched `speech_id` or `session_id` for one playback is rejected.

The framework does not implement an audio player.

## 16. Viseme event

```json
{
  "viseme_id": "viseme-1",
  "start_ms": 0,
  "duration_ms": 120,
  "sequence": 0,
  "speech_id": "speech_...",
  "session_id": "desktop",
  "metadata": {}
}
```

Time is always milliseconds. `viseme_id` is an opaque developer-defined cue; it is not a Live2D parameter name or a 3D bone name.

Runtime constraints:

- `start_ms` is an integer >= 0;
- `duration_ms` is an integer >= 1;
- `sequence` is an integer >= 0;
- boolean values are rejected for integer fields.

`VisemeSequenceTracker` enforces:

- sequences are independent per `(session_id, speech_id)`;
- sequence may have gaps;
- sequence must not move backwards;
- duplicate identical sequence is idempotent;
- same sequence with a different `viseme_id` is rejected.

The protocol has no `playback_id`; direct association with a playback instance is not claimed. Association is through `speech_id`.

## 17. Action feedback

```json
{
  "request_id": "act_...",
  "status": "completed",
  "result": {},
  "error": "",
  "session_id": "desktop",
  "timestamp_ms": 0
}
```

`status` may be `accepted`, `running`, `completed`, `denied`, `failed`, or `cancelled`.

`ActionFeedback` rejects unknown status values at construction. `request_id` is non-empty.

## 18. Capability descriptor

```json
{
  "name": "viseme",
  "supported": true,
  "version": "0.1",
  "description": "carrier-neutral viseme cue",
  "metadata": {}
}
```

A carrier must not imply unsupported capabilities. `MockDesktopPetAdapter` declares only what it simulates.

`DesktopPetAdapter.send()` enforces:

```text
ExpressionIntent     -> expression
ActionRequest        -> action
SpeechIntent         -> speech
AudioPlaybackEvent   -> audio_playback
VisemeEvent          -> viseme
```

Unsupported, missing, or `supported=false` capabilities return a rejection without dispatching. The rejection includes `ok=false`, `allowed=false`, the missing capability and the relevant request id.

## 19. EventResult

`EventResult` is now a public protocol and is exported from `oaf`:

```json
{
  "event_id": "evt_...",
  "status": "processed",
  "outputs": [],
  "error": "",
  "duplicate": false
}
```

Allowed status: `processed`, `duplicate`, `failed`.

Schema: `protocols/events/event-result.schema.json`.

## 20. AdapterStatus

`DesktopPetAdapter.status()` returns a typed `AdapterStatus`, while retaining mapping-style access for existing callers:

```json
{
  "adapter_id": "mock-desktop-pet",
  "lifecycle": "started",
  "connection_state": "connected",
  "healthy": true,
  "capabilities": ["text", "expression", "action", "speech", "audio_playback", "viseme", "status", "reconnect"],
  "updated_at": "...",
  "last_error": "",
  "metadata": {}
}
```

Schema: `protocols/state/adapter-status.schema.json`.

## 21. Long-running ports (v1.1)

The optional runtime ports are structural protocols, not additional core
classes:

- `SessionStore` — `load`, `append`, `reset`, `summary`, `set_summary`,
  `compact`;
- `EventStore` — `append`, `replay`, `has`;
- `MemoryStore` — `remember`, `recall`, `mark_used`, `supersede`, `archive`,
  `all`.

`ContextAssembler` builds a message list from a `SessionStore` and a
`ContextPolicy`. `ProactivePolicy`, `AutonomyPolicy`, `OutboundPolicy` and
`ContinuityAnchor` are pure decision helpers. They do not call a model, send a
message or mutate platform state.

The JSON/JSONL stores in `oaf.persistence` are single-process development
references. The event protocol remains `0.1`; new fields are optional. See
[LONG_RUNNING.md](LONG_RUNNING.md).
