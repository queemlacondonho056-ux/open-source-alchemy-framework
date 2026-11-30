# Environment Guide

## 1. Role of an environment adapter

An environment adapter translates between a real environment and the public protocol.

It owns:

- input validation;
- identity/session mapping;
- capability declaration;
- permission and consent;
- rate limiting;
- output delivery;
- connection health;
- platform-specific error handling.

The core owns none of the platform details.

## 2. Base contract

```python
class BaseEnvironmentAdapter:
    adapter_id: str
    capabilities: tuple[str, ...]

    def start(self, core=None): ...
    def stop(self): ...
    def health(self): ...
    def send(self, intent): ...
    def receive(self, event): ...
```

`receive()` hands an event to the core. `send()` delivers an `ExpressionIntent` to the environment.

An adapter may be read-only, write-only, or both; declare that in `capabilities`.

## 3. Included adapters

### LocalChatAdapter

- receives text;
- builds context from the core;
- calls the supplied LLM adapter;
- wraps the reply in `ExpressionIntent`;
- delivers and records it.

No network, no account.

### MockEnvironmentAdapter

- emits synthetic events;
- captures outbound intents;
- used by tests and protocol examples.

No network, no account.

### DesktopPetAdapter

`DesktopPetAdapter` is a carrier-neutral desktop-pet boundary built on `BaseEnvironmentAdapter`.

It declares:

```text
text
expression
action
speech
audio_playback
viseme
status
reconnect
```

It passes:

- user text via `Event`;
- character text via `ExpressionIntent`;
- side effects via `ActionRequest` and `ActionFeedback`;
- speech requests via `SpeechIntent`;
- playback state via `AudioPlaybackEvent`;
- lip-sync cues via `VisemeEvent`;
- lifecycle/connection status and capability descriptors.

`MockDesktopPetAdapter` is an in-memory implementation. It loads no model, play no audio, calls no TTS and uses no network.

Capability checks are enforced in `send()`:

```text
ExpressionIntent     -> expression
ActionRequest        -> action
SpeechIntent         -> speech
AudioPlaybackEvent   -> audio_playback
VisemeEvent          -> viseme
```

A missing or `supported=false` capability is rejected before dispatch. The rejection has `ok=false`, `allowed=false`, a capability name, and the relevant request id. `receive_text()` also requires `text`.

Playback events are checked by `AudioPlaybackTracker`; terminal states cannot reopen. Viseme sequences are checked per `(session_id, speech_id)` by `VisemeSequenceTracker`; gaps are allowed, backwards sequences and conflicting duplicates are rejected.

`status()` returns a typed `AdapterStatus` with mapping-style access; `health()` returns a dictionary for existing health checks.

The interface is intentionally independent of Live2D parameters and 3D bones. A concrete carrier maps opaque `viseme_id` values to its own renderer.

**This repository does not include a concrete Live2D or Godot 3D adapter, a model, audio, textures or a complete desktop pet.**

## 4. Message flow

```text
external message
  → adapter validation
  → Event
  → core.receive_event()
  → core.build_context()
  → LLM adapter
  → ExpressionIntent
  → adapter.send()
  → external output
```

## 5. Capability declaration

Examples:

```text
text_in
text_out
image_in
audio_out
actions
session
```

Declare only what the adapter actually supports. A missing capability should produce a clean rejection, not a fabricated action.

## 6. Permissions and consent

A production adapter should define:

- who may send input;
- who may receive output;
- whether logging/recording is enabled;
- how consent is obtained;
- how a user can mute/delete/export;
- what happens in public vs private contexts.

The public examples do not implement authentication or consent UI.

## 7. Error mapping

Map platform failures into stable protocol errors:

```text
connection_lost
rate_limited
permission_denied
invalid_input
delivery_failed
unsupported_capability
```

Do not expose raw tokens, cookies or full response bodies in logs.

## 8. Async and long-running environments

For asynchronous transports:

- acknowledge only after validation;
- keep event ids stable across retries;
- expose a delivery status;
- bound queues;
- define backpressure and drop policy;
- do not let unbounded history become a hidden prompt.

## 9. Future carriers

### Live2D / desktop pet

The public `DesktopPetAdapter` is the integration boundary. It consumes `ExpressionIntent`, `ActionRequest`, `SpeechIntent`, `AudioPlaybackEvent` and `VisemeEvent`.

A concrete Live2D implementation maps opaque `viseme_id`/action ids to its own parameters and animations. It must supply its own legally usable model and assets.

The framework does not include a Live2D model, SDK copy or complete desktop pet implementation.

### 3D / game

Treat as a visual/audio carrier. Keep animation and speech separate from the character core. The same `DesktopPetAdapter` protocol can be implemented by a Godot 3D carrier with its own bone mapping.

### Web / chat

Implement authentication, session isolation and rate limits outside the core.

### Bilibili / social platforms

Require platform-specific approval, account safety, content policy and rate limits. This repository does not include real connectors. Never automate personal accounts without explicit authorization and platform compliance.

### ROS2 / physical robots

**Mandatory separate safety control layer.** The LLM must not directly command actuators.

A safe architecture:

```text
LLM → ActionRequest → policy/approval → bounded command
     → safety controller (watchdog, limits, e-stop)
     → ROS2 / hardware
```

Requirements:

- hard limits outside the model;
- human approval for hazardous actions;
- watchdog and fail-safe;
- audit logging;
- no network-exposed unrestricted control;
- simulation-first testing.

This repository only provides the conceptual action/policy interface; it does not implement robot control.

## 10. Adapter test checklist

- start/stop;
- health;
- valid/invalid input;
- duplicate input;
- output intent;
- permission denial;
- platform error;
- no credential leakage;
- no core changes required.
