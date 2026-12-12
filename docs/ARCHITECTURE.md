# Architecture

## 1. Purpose of this document

This document separates four things that are often confused:

1. the **observed design** extracted from a private reference system;
2. the **generalized architecture** proposed for public use;
3. the **public interfaces** in this repository;
4. the **mock implementation** used to demonstrate the interfaces.

It does not disclose private implementation details.

## 2. Overall diagram

See [ARCHITECTURE.svg](ARCHITECTURE.svg) for the visual version.

```text
                         ┌───────────────────────────┐
                         │        Soul / 灵魂         │
                         │ lifecycle · coordination  │
                         │ events · context · status │
                         └─────────────┬─────────────┘
                                       │
          ┌───────────────┬────────────┼────────────┬───────────────┐
          │               │            │            │               │
   ┌──────▼──────┐ ┌──────▼─────┐ ┌───▼─────┐ ┌────▼─────┐ ┌───────▼────────┐
   │ Personality │ │   Memory   │ │ Wishes  │ │   LLM    │ │  Environment   │
   │  人格        │ │   记忆      │ │  愿望   │ │ Adapter  │ │  adapter       │
   └──────┬──────┘ └──────┬─────┘ └───┬─────┘ └────┬─────┘ └───────┬────────┘
          │               │            │            │               │
          └───────────────┴────────────┴────────────┴───────────────┘
                                       │
                              Context bundle
                                       │
                              Expression intent
                                       │
                              Environment output
```

The diagram is conceptual. The soul is the enabling/organizing mechanism; it is not necessarily one box in a deployment.

## 3. Layers

### 3.1 Whole architecture layer

Defines:

- the parts: soul, personality, memory, wishes, environment;
- their positions;
- their relationships;
- the lifecycle and feedback loops.

The uniqueness is in the **organization**, not in an isolated API.

### 3.2 Public core interface layer

`oaf.core.soul_core.SoulCore` exposes:

```text
init()
start()
tick()
shutdown()
register_module()
receive_event()
build_context()
deliver()
status()
```

The contract can be implemented by one object or distributed across services. `MockSoulCore` is one in-process demonstration.

### 3.3 Module layer

A module has:

- an identity;
- declared capabilities;
- lifecycle hooks;
- optional event handling;
- context contribution;
- a status report.

Modules are isolated: a failure in one module is recorded and does not silently crash the whole core.

### 3.4 Environment layer

Environment adapters translate between external media and the public protocol. They own:

- ingress validation;
- capability declaration;
- permission checks;
- delivery;
- connection health;
- platform-specific errors.

The core does not know about QQ, WeChat, HTTP, WebSocket, Live2D, Godot or ROS2.

`DesktopPetAdapter` is a public carrier-neutral specialization for desktop environments. It declares text, expression, action, speech, playback, viseme, status and reconnect capabilities. The concrete Live2D/3D mapping stays in the developer's adapter.

#### 3.4.1 Environment layers and channel coordination

The public environment contract distinguishes three layers:

- **embodied** — sensors and actuators; an independent safety gate is mandatory;
- **virtual-direct** — desktop pet, local chat, voice, video;
- **social** — public/semi-public platforms with rate, approval and provenance.

A `ChannelCoordinator` maps an adapter request to a stable layer, session,
surface and capability set. It is a small policy library, not a service and not
a second character. See [ENVIRONMENT_LAYERS.md](ENVIRONMENT_LAYERS.md).

All timestamps crossing an adapter boundary follow the RFC 3339 contract in
[TIMESTAMPS.md](TIMESTAMPS.md).

### 3.5 Expression and action layer

`ExpressionIntent` describes what the character wants to express:

```text
text
emotion
actions
voice
session_id
metadata
```

`ActionRequest` describes a side effect and carries a safety level. `SafetyPolicy` decides whether it is allowed, denied, or requires approval.

A presentation carrier may ignore unsupported fields. It must not invent capabilities it does not have. Desktop speech/playback/viseme protocols are carrier-neutral; no Live2D parameter or 3D bone name is part of the core.

Protocol records describe data; state guards (`AudioPlaybackTracker`, `VisemeSequenceTracker`) validate event order in the adapter layer. This keeps terminal playback from reopening and keeps one speech's viseme sequence from moving backwards without adding a scheduler to the protocol classes.

## 4. Lifecycle

```text
created
  → initialized
  → starting
  → running
  → stopping
  → stopped
```

`failed` is a terminal/reporting state for explicit failures. Module-level failures are isolated and recorded in `errors`; the core may continue running.

Rules:

- modules register before `start()`;
- duplicate module ids fail fast;
- `tick()` requires running;
- `receive_event()` requires running;
- `shutdown()` is idempotent;
- a stopped core is not silently restarted; create a new instance.

## 5. Event flow

```text
Environment message
  → Event(event_id, source, session_id, payload)
  → EventProcessor deduplicates by event_id
  → module.on_event(core, event)
  → outputs: ExpressionIntent / ActionRequest / dict
  → status: processed / duplicate / failed
```

Properties:

- idempotency by `event_id`;
- module failures are isolated;
- the event carries protocol version and status;
- asynchronous transports may acknowledge early, but must expose eventual status;
- duplicate events are not dispatched again.

## 6. Context flow

```text
build_context(session_id, user_text)
  → each module.contribute_context(...)
  → ContextBundle
       personality
       memories
       wishes
       shared
  → ContextBundle.system_prompt()
  → developer's LLM adapter
```

The core does not hard-code a prompt format. `ContextBundle.system_prompt()` is a minimal convenience, not a universal prompt.

## 7. Feedback flow

```text
delivery / environment result
  → events
  → module state
  → next context
```

The public mock records deliveries. A real implementation may route feedback to memory, wishes, affect, logging or evaluation. Feedback is an explicit module concern, not an invisible side effect.

## 8. Observed reference design vs public design

| Concern | Observed in reference | Public version |
|---|---|---|
| Soul | Distributed across lifecycle, state, runtime, routing and feedback | `SoulCore` contract + `MockSoulCore` |
| Personality | Loaded from private character files | Blank developer-supplied template |
| Memory | Long-lived structured records, retrieval, consolidation | Schema + minimal in-memory double |
| Wishes | Persistent priorities and candidate generation | Record + minimal active list |
| Environment | Several bespoke platform integrations | Generic adapter protocol + local/mock |
| Context | Per-turn rebuild from modules | ContextBundle + module contributions |
| Feedback | Events drive state, memory and wish updates | Event/delivery contracts + module hooks |
| A/B | Conceptually preserved | No code mapping; intentionally undefined |

The public version does not claim to reproduce the private system's behavior.

## 9. Long-term interaction

The architecture expects repeated turns, not one-shot prompts. A developer can add:

- persistent memory;
- consolidation;
- retrieval ranking;
- wish competition;
- internal triggers;
- environment state;
- evaluation.

The minimal core still does not implement these behaviors. Version 1.1 adds
optional **ports** for them: `SessionStore`, `EventStore` and `MemoryStore` in
`oaf/ports.py`, with small JSON/JSONL reference stores in
`oaf/persistence.py`. `ContextPolicy` and `ContextAssembler` cover the context
window and rolling summary; `ProactivePolicy`, `AutonomyPolicy` and
`OutboundPolicy` cover timing, activation limits and outbound approval.
`ContinuityAnchor` optionally fingerprints supplied identity sources.

These are contracts and development reference implementations, not production
databases or platform integrations. A deployment must supply its own durable
storage, summarizer, consent model and environment adapters. The contracts
reserve room without pretending to implement a production system.

## 10. Deployment shapes

### Single process

All modules and the mock/real core in one process. This is the default example.

### Multi-process

The core interface becomes an RPC boundary. Events need correlation ids and durable status; otherwise duplicate/lost events become likely. Adapters should resolve sessions/surfaces through the same channel coordinator rules and normalize timestamps at the boundary.

### Distributed

The soul's enabling role may span services, but the public contract must still define:

- ownership;
- ordering;
- retries;
- idempotency;
- health;
- failure semantics.

Distributed does not mean the soul is reduced to a message bus.

## 11. Presentation carriers

Live2D, 3D, web, desktop pet, game and robot are **parallel carriers**, not different souls.

The public `DesktopPetAdapter` supplies the shared upper-layer protocol. A concrete Live2D or Godot adapter maps opaque expression/action/viseme ids to its own renderer. The framework does not ship those carriers or their assets.

A carrier consumes `ExpressionIntent` and reports what it can do. A robot carrier must add a separate safety layer; no language model output may directly drive actuators.

## 12. What is not defined

- concrete A/B code mapping;
- private soul internals;
- production memory;
- production wish generation;
- real social connectors;
- authentication and multi-tenancy;
- physical-world safety;
- final license.
