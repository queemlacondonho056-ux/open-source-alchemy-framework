# 四相炼成框架
## 面向多模态虚拟角色的模块化 Agent 系统

**虚拟角色通用炼成阵**

A neutral, runnable architecture kit for building a virtual character from a blank personality.

> **A forge, not a finished sword.**  
> **一座炼成阵，不是一个炼成结果。**

This repository provides structure, contracts and a mock runtime. It does **not** provide a ready-made character, a private soul implementation, a real social connector, an LLM account, or a production memory system.

**What this is:** a neutral architecture, protocol and adapter kit for building a virtual character from a blank personality, with an optional desktop-pet interface.

**What this is not:**

- not a pre-made personality;
- not a copy of any specific private character;
- does not include any private character persona, memories, experiences or assets;
- not a proof that consciousness has been implemented;
- not a complete production agent platform;
- not a physical-robot safety system;
- not a complete Live2D desktop-pet product;
- does not include any specific Live2D character assets;
- does not include a real voice model or pre-made character memory.

## Design philosophy

We do not try to prescribe what a virtual character must eventually become. We provide an open architecture in which a character can begin with an initial personality, accumulate experiences, form memories and wishes, and develop distinct individual characteristics through continuing interaction.

The goal is not to build a more convincing pet, and not to create a tool that always obeys its designer. It is to explore how to build a virtual individual that deserves to be taken seriously and has room for continued development.

> **We design the conditions for growth, not the endpoint of growth.**
>
> **我们设计成长的条件，而不是规定成长的终点。**
>
> **We provide a forge, not a predetermined result.**
>
> **我们提供炼成阵，而不预先决定最终炼成什么。**

Respect does not remove engineering boundaries. It does not grant unrestricted external actions, bypass human approval, or remove physical-device safety controls. It means the character is not reduced to an obedience score, a dependency metric, or a fixed script.

The desktop pet is only one presentation carrier. Live2D, 3D models and voice are not the character's ontological core, and a character is not limited to being a desktop pet. The same core can be connected to a game, a sandbox, a web environment, or a future embodied robot.

Nothing here claims that the Mock core, personality data, memory, wishes or reflection prove subjective consciousness, real feeling, or autonomous consciousness. Engineering capability, ethical design intent, and the open question of consciousness must remain distinct.

## Quick start

Requirements: Python 3.12+, standard library only.

Install from PyPI:

```bash
python -m pip install open-source-alchemy-framework
python -c "import oaf; print(oaf.__version__)"
```

The installed package contains the modules, the 14 protocol schemas and the blank
personality template. The `examples/` directory is only in the source repository,
so the demo below requires a checkout.

After cloning or unpacking the repository, run from the project root:

```bash
cd open-source-alchemy-framework
python -m examples.minimal_character.run
```

For local development, create a project-local virtual environment and install the test extra:

```bash
python -m pip install -e ".[dev]"
python -m examples.minimal_character.run
python -m unittest discover -s tests -v
```

Expected demo line:

```text
[mock] Hello, alchemy framework.
```

No API key is read. No network call is made. The demo uses only fictional example data.

## Desktop Pet Interface

The framework now provides a carrier-neutral desktop-pet integration boundary:

```text
DesktopPetAdapter
  ├─ text input/output events
  ├─ ExpressionIntent
  ├─ ActionRequest / ActionFeedback
  ├─ SpeechIntent
  ├─ AudioPlaybackEvent
  ├─ VisemeEvent
  ├─ lifecycle / connection status
  └─ CapabilityDescriptor
```

`MockDesktopPetAdapter` exercises the protocol without loading a model, playing audio, connecting to TTS, or accessing the network.

Protocol objects validate their own core fields. Playback transitions are enforced by a state tracker, capability declarations are enforced before dispatch, and viseme sequences are checked per speech/session. These are runtime guards, not a claim of a full media engine.

**Asset boundary:** this repository provides the desktop-pet **interface only**. It does not include, package, copy or migrate any Live2D model, texture, motion, expression, voice model, audio, or complete desktop-pet implementation. Developers must supply their own legally usable character assets and renderer.

The same upper-layer protocol can be implemented by a Live2D carrier, a Godot 3D carrier, or another desktop renderer. No Live2D SDK or model format is required by the core.

## What you can do with it

- Define your own blank-start personality.
- Replace the memory and wish modules with your own implementations.
- Plug in your own LLM through a small adapter.
- Add a local chat, CLI, game, Live2D, 3D or robot environment adapter.
- Keep the same event/context/feedback contracts while changing the underlying technology.
- Use the mock core as an executable specification, not as a claim about consciousness.

## Long-running runtime (v1.1)

Version 1.1 adds optional ports for applications that need to survive restarts:

```python
from oaf import (
    ContextAssembler, ContextPolicy, JsonSessionStore,
    JsonlEventStore, JsonMemoryStore,
)
```

The public package still ships no character content and no production database.
The new pieces are:

- `oaf/ports.py` — `SessionStore`, `EventStore`, `MemoryStore` protocols;
- `oaf/persistence.py` — JSON/JSONL reference stores;
- `oaf/context.py` — history window, rolling summary, compaction policy;
- `oaf/policies.py` — proactive, autonomy, outbound and approval policies;
- `oaf/continuity.py` — optional identity fingerprint;
- `oaf/migrations.py` — additive state-schema migration.

See [LONG_RUNNING.md](docs/LONG_RUNNING.md) for the contracts and tradeoffs.
The reference stores are single-process development stores, not a production
database.

## Environment interface layers

The framework separates environments into three layers. The contracts are public;
real platform and hardware connectors are intentionally out of scope.

| Layer | Examples | Boundary |
| --- | --- | --- |
| Embodied | robot body, actuators, sensors | independent safety gate; a model never drives actuators directly |
| Virtual-direct | desktop pet, local chat, voice, video | direct interaction; expressions, speech and media stay in the adapter |
| Social | public/semi-public platforms, other agents | rate limits, approval, provenance and audit; no private context |

All layers share one core identity. A layer is an environment boundary, not a
second character. Adapters resolve their session, visibility and capability
through `ChannelCoordinator`; they do not build personality or memory.

```python
from oaf import ChannelCoordinator, ChannelRequest, ChannelSpec, EnvironmentLayer

coordinator = ChannelCoordinator()
coordinator.register(ChannelSpec(
    channel_id="desktop",
    layer=EnvironmentLayer.VIRTUAL_DIRECT,
    session_prefix="desktop",
    capabilities=("text_in", "text_out", "expression", "speech"),
    media=("image",),
    single_session=True,
))
coordinator.register(ChannelSpec(
    channel_id="public-feed",
    layer=EnvironmentLayer.SOCIAL,
    session_prefix="social",
    capabilities=("text_in", "text_out"),
    surfaces=("public",),
    default_surface="public",
))
route = coordinator.route(ChannelRequest(
    channel="desktop", peer_id="owner", idempotency_key="msg-42",
))
```

See [ENVIRONMENT_LAYERS.md](docs/ENVIRONMENT_LAYERS.md) for the layer rules and
the coordinator contract.

## Timestamp contract

> 时间戳统一：从本版本起，框架内所有事件、状态快照、适配器导入和持久化记录都使用
> 带时区的 RFC 3339 时间；新模块必须先接入 `oaf.time`，再接入核心。

Every stored timestamp is an **RFC 3339 string with an explicit offset**; the
canonical form is UTC with millisecond precision. Naive timestamps are accepted
only at an import boundary and must be normalized before storage.

```python
from oaf import utcnow, normalize_timestamp, timestamp_key

utcnow()                                      # new event clock
normalize_timestamp("2026-12-13T08:34:50.123+08:00")
timestamp_key(value)                          # sort by real time
```

- new modules use `utcnow()`, never `datetime.now().isoformat()`;
- adapters normalize imported timestamps with `normalize_timestamp()`;
- replay and memory recency sort with `timestamp_key()`, never `str(ts)`;
- `Event.timestamp` and `StateSnapshot.timestamp` follow this contract.

This rule applies to every current and future environment layer. See
[TIMESTAMPS.md](docs/TIMESTAMPS.md) and the helpers in `oaf/time.py`.

## Developer entry points

```text
examples/custom_modules/       replace personality, memory and wishes
examples/custom_llm/           OpenAI-compatible adapter with a mock transport
examples/custom_environment/   custom carrier and capability lifecycle
examples/multi_character/      two isolated characters in one process
examples/persistent_runtime/   session, event and memory stores
examples/proactive_policy/     proactive and wish-activation decisions
```

Docs:

- [GETTING_STARTED.md](docs/GETTING_STARTED.md)
- [DEVELOPER_GUIDE.md](docs/DEVELOPER_GUIDE.md)
- [MODULE_DEVELOPMENT.md](docs/MODULE_DEVELOPMENT.md)
- [LLM_INTEGRATION.md](docs/LLM_INTEGRATION.md)
- [ENVIRONMENT_ADAPTER.md](docs/ENVIRONMENT_ADAPTER.md)
- [ENVIRONMENT_LAYERS.md](docs/ENVIRONMENT_LAYERS.md) — embodied / virtual-direct /
  social layers and the channel coordinator contract
- [TIMESTAMPS.md](docs/TIMESTAMPS.md) — RFC 3339, normalization and sort rules
- [MULTI_CHARACTER.md](docs/MULTI_CHARACTER.md)
- [LONG_RUNNING.md](docs/LONG_RUNNING.md) — persistence, context compaction,
  proactive/autonomy policies, continuity and migration

The package version is `1.2.0`; the previous release label was `v1.1.0`.

## Repository map

```text
docs/                 architecture, concept, interface, extension guides
protocols/            JSON Schema contracts
oaf/                  public package
  core/               lifecycle, coordination, event processing, status, mock core
  modules/            module base, blank personality, minimal memory/wishes, LLM adapter
  adapters/           environment base, local chat, mock environment, desktop pet
  environments.py     environment layers, channel registry and coordinator
  time.py             canonical RFC 3339 timestamps and sort keys
  ports.py            optional long-running storage protocols
  persistence.py      JSON/JSONL reference stores
  context.py          history, summaries, compaction policy
  policies.py         proactive, autonomy, outbound and approval policies
  continuity.py       optional identity anchor
  migrations.py       additive state-schema migration
templates/            blank personality template
examples/             runnable minimal character
tests/                independent tests
```

## The five-part architecture

```text
Soul / 灵魂
  ├─ Personality / 人格
  ├─ Memory / 记忆
  ├─ Wishes / 愿望
  └─ Environment interfaces / 环境接口
```

The **Soul** is defined as the core mechanism through which all modules, including the soul itself, are able to operate. It is not just a message router, a personality container, or an LLM wrapper. The public framework expresses it as a lifecycle/coordination contract. The mock is a demonstration, not the private implementation.

`A` is the **subject**; `B` is the **foundation**. Their concrete code mapping is intentionally undefined in this version. Do not infer it from the mock.

## Origin: the notebook sketch

The architecture was not designed in code first. It was drawn by hand on **2026-11-23**, before the first commit, and refined across six pages of the same notebook. Those pages are kept here as the primary source of the design.

<img src="https://raw.githubusercontent.com/queemlacondonho056-ux/open-source-alchemy-framework/main/docs/design/origin/01-core-four-nodes.jpg" width="430" alt="First sketch: personality, memory and wishes around the soul">

The first sheet fixes four nodes and names each one in plain language:

| Node | Handwritten note | Meaning |
|---|---|---|
| 人格 / Personality | 角色设定 | the character sheet; it **shapes** (塑造) the soul |
| 记忆 / Memory | 存储反馈机制（模拟人类记忆机制） | a storage-and-feedback mechanism modelled on human memory; it feeds the soul |
| 愿望 / Wishes | 由三者构成的复杂系统涌现 | not an input field but something that *emerges* from the other three |
| 灵魂 / Soul | LLM 接入 | the point where the model is attached |

Two relations are drawn immediately: personality **shapes** the soul, and the soul and wishes are **mutually** connected — wishes are not merely outputs of the soul; they flow back into it.

<img src="https://raw.githubusercontent.com/queemlacondonho056-ux/open-source-alchemy-framework/main/docs/design/origin/02-environment-interface.jpg" width="430" alt="Second sketch: the environment interface closes the loop">

The second sheet notices what the first one is missing: a character that never meets anything cannot grow. It adds 环境接口 — an **environment interface** facing outward to 社交软件 / 桌宠 / 其它 — and wraps the whole system in a single enclosing loop.

<img src="https://raw.githubusercontent.com/queemlacondonho056-ux/open-source-alchemy-framework/main/docs/design/origin/03-slow-influence.jpg" width="430" alt="Third sketch: slow influence, internal and external triggers">

The third sheet adds the two ideas that later became separate subsystems:

- **缓慢影响 / slow influence** — memory should not only feed the soul in the moment, it should slowly reshape personality over time. This is what continuity anchors (`oaf/continuity.py`) and the memory lifecycle in `oaf/persistence.py` exist for.
- **内部触发 / 外部触发** — the soul can be moved either by an internal wish or by an external event, and those two paths are not the same. This became the proactive policy in `oaf/policies.py`.

The remaining sheets rework the same loop — which arrow is solid, which is dashed, and where the environment interface belongs — until the reading holds.

<img src="https://raw.githubusercontent.com/queemlacondonho056-ux/open-source-alchemy-framework/main/docs/design/origin/04-environment-loop.jpg" width="430" alt="Fourth sketch: environment interface in the loop">
<img src="https://raw.githubusercontent.com/queemlacondonho056-ux/open-source-alchemy-framework/main/docs/design/origin/05-refined-loop.jpg" width="430" alt="Fifth sketch: refined loop">

The last page leaves an open question in the margin: whether the soul itself should be split into a fast part and a slow part, and whether wishes should be recorded locally as they form. That question is deliberately still open — v1.2.0 ships one soul core, not two.

<img src="https://raw.githubusercontent.com/queemlacondonho056-ux/open-source-alchemy-framework/main/docs/design/origin/06-fast-and-slow.jpg" width="430" alt="Sixth sketch: the fast/slow question">

Two later sheets carry the design much further.

<img src="https://raw.githubusercontent.com/queemlacondonho056-ux/open-source-alchemy-framework/main/docs/design/origin/07-extension-list.jpg" width="430" alt="Seventh sketch: extension list, 2026-12-05">

The sheet from **2026-12-05** is a list of what the character needs before it can be
more than a chat window:

1. **context pollution → a self-maintenance routine** (洗濯, "washing") — the character
   should clean its own context instead of waiting to be restarted;
2. **changing hardware → a three-step routine** (transfer / test / retire) with a
   per-device backup habit;
3. **embodied intelligence → OAF and ROS cooperating in layers**;
4. **a rhythm mechanism → the real "internal trigger"**;
5. **the environment interface and the memory have to be layered**: layer 1 embodied
   robot (core, not implemented), layer 2 desktop pet and everyday chat software,
   layer 3 social platforms.

<img src="https://raw.githubusercontent.com/queemlacondonho056-ux/open-source-alchemy-framework/main/docs/design/origin/08-dual-brain-and-layers.jpg" width="430" alt="Eighth sketch: dual-speed soul and layered interface, 2026-12-11">

The sheet from **2026-12-11** answers the question left open on page six: the soul is
drawn as 快脑 and 慢脑 — a **fast half** that runs locally and always, and a **slow half**
that is the LLM called on demand. Two more ideas appear with it:

- **节律与疲劳 / rhythm and fatigue** — the character acts on its own initiative because
  time passes, not only because a message arrives. That is what makes the "internal
  trigger" real instead of a scheduled job.
- the interface is drawn again as a stack of three layers, and the page is split into
  **核心层 (core)** and **角色外部 (external)**.

The framework keeps the *shape* of these ideas — three environment layers in
`oaf/environments.py`, trigger sources in `oaf/policies.py` — but not a dual-speed soul.
v1.2.0 still ships one soul core; that gap is deliberate, not an oversight.

### What survived from the notebook

| Notebook | Code |
|---|---|
| 人格 shapes 灵魂 | `BlankPersonalityModule.contribute_context()` → `personality` |
| 记忆 feeds 灵魂 | `InMemoryMemoryModule` and the persistent memory store → `memories` |
| 缓慢影响 | continuity anchors, memory lifecycle and reinforcement |
| 灵魂 ↔ 愿望 | `SimpleWishModule.contribute_context()` → `wishes`, plus `on_event()` feedback |
| 内部触发 / 外部触发 | `oaf/policies.py` proactive rules, with an explicit trigger source |
| 节律与疲劳 (rhythm, fatigue) | still a design direction: the policy layer can carry it, the timing itself is not built in |
| 环境接口分层 (three layers) | `EnvironmentLayer` in `oaf/environments.py`: embodied / virtual-direct / social |
| 环境接口 ↔ 环境 | `BaseEnvironmentAdapter` (`LocalChatAdapter`, `DesktopPetAdapter`, `MockEnvironmentAdapter`) |
| 愿望 is emergent | wishes are contributed per turn from module state, not hard-coded as a script |
| 快脑 / 慢脑 (fast and slow soul) | **not implemented** — v1.2.0 ships one soul core |

> These are photographs of the author's own notebook, published as they were written.

## Architecture at a glance — the Soul at the centre

The **Soul core** is not one layer among others: it is the mechanism through which personality, memory, wishes, environment adapters, protocols and resources all operate.

Each module plugs in through `contribute_context()` and answers with structured context (`personality`, `memories`, `wishes`); adapters receive events and send expression intents. The arrows are therefore bidirectional: the Soul pulls context in, and pushes intents out. The protocol and resource layers are the shared substrate underneath.

The diagram also shows where the 2026-12-11 sheet points: a soul drawn in two speeds, and an interface drawn in three layers. In v1.2.0 only the interface layers are real code (`EnvironmentLayer`); the fast/slow split is still a drawing on a page, and the picture says so rather than pretending otherwise.

![Architecture: the Soul and its modules](https://raw.githubusercontent.com/queemlacondonho056-ux/open-source-alchemy-framework/main/docs/ARCHITECTURE_LAYERS.svg)


<details>
<summary>Plain-text version</summary>

```text
                     +----------------+
                     |  Personality   |
                     +--------+-------+
             slow influence   | shapes
                              v
 +--------+   +--------------------------------+   +----------------+
 | Memory |-->|           SOUL CORE            |-->|  Environment   |
 | store  |   |  +----------+  +-------------+ |   |  interface     |
 | decay  |   |  |Fast brain|  | Slow brain  | |<--|  1 embodied    |
 +--------+   |  | local    |  | LLM on call | |   |  2 pet · chat  |
              |  +----------+  +-------------+ |   |  3 social      |
 +--------+   |  coordination · delivery policy|   +----------------+
 | Rhythm |-->|                                |            |
 | fatigue|   +---------------+---------------+            v
 +--------+                   |                   +----------------+
                              v                   |    External    |
                    +----------------+            |   environment  |
                    |     Wishes     |            +----------------+
                    +----------------+
 ----------------------------------------------------------------
   Protocol layer   (dataclasses + 14 JSON Schemas)
 ----------------------------------------------------------------
   Resource layer   (oaf.resources · protocols/ · templates/)
 ----------------------------------------------------------------
```

</details>

The protocol and resource layers define contracts only: no character persona, memory or wish content ships with them.

## Three data flows

| Flow | Call chain |
|---|---|
| Event in | environment → `ChannelCoordinator.route()` → `adapter.receive(event)` → `core.receive_event()` → `EventProcessor` → module `on_event()` → `EventResult` |
| Context build | `core.build_context(session, text)` → each module `contribute_context()` → merged `ContextBundle` |
| Expression out | `core.deliver(intent)` → `SafetyPolicy.check()` → `DeliveryReceipt` → `adapter.send(intent)` |

`ContextBundle` merges per field: `personality` by `update`, `memories` and `wishes` by `extend`, everything else into `shared`.

## Extension points

| Replace | Subclass / implement | Required | Optional |
|---|---|---|---|
| Personality | `Module` (`module_id = "personality"`) | `contribute_context()` returning `{"personality": {...}}` | `on_start`, `tick`, `status` |
| Memory | `Module` | `contribute_context()` returning `{"memories": [...]}` | own `remember` / `recall` |
| Wishes | `Module` | `contribute_context()` returning `{"wishes": [...]}` | own `feedback` |
| LLM | `BaseLLMAdapter` / `LLMAdapter` | `complete(messages, **kwargs) -> str` | `adapter_id` |
| Environment or pet | `BaseEnvironmentAdapter` | `send(intent) -> dict` | `start`, `stop`, `health` |
| Channel routing | `ChannelCoordinator` / `ChannelSpec` | `route(ChannelRequest)` | layer, session, surface, capabilities |
| Timestamps | `oaf.time` | `utcnow()` / `normalize_timestamp()` | `parse_timestamp`, `timestamp_key`, `is_aware` |
| Whole kernel | `SoulCore` (ABC) | the nine abstract methods | — |

## Embedding recipes

Minimal runnable core:

```python
from oaf import (MockSoulCore, BlankPersonalityModule, InMemoryMemoryModule,
                 SimpleWishModule, LocalChatAdapter, EchoLLMAdapter)

core = MockSoulCore(name="my-app")
core.register_module(BlankPersonalityModule.from_file(
    "templates/blank_personality/personality.json"))
core.register_module(InMemoryMemoryModule())
core.register_module(SimpleWishModule())
core.init(); core.start()          # register every module before start()

chat = LocalChatAdapter(core, EchoLLMAdapter())   # swap in your own LLM adapter
chat.start(core)
print(chat.send_text("hello", session_id="demo").text)
core.shutdown()
```

Replace memory with your own store:

```python
from oaf import Module

class MyMemory(Module):
    module_id = "my-memory"
    capabilities = ("memory", "recall")

    def __init__(self, store): self.store = store

    def contribute_context(self, core, session_id, user_text):
        return {"memories": self.store.search(session_id, user_text, limit=5)}
```

Contribute structured context only; do not build the final prompt inside a module.

Plug in your own LLM:

```python
from oaf import BaseLLMAdapter

class MyLLM(BaseLLMAdapter):
    adapter_id = "my-llm"
    def complete(self, messages, **kwargs) -> str:
        return my_client.chat(messages, **kwargs)
```

`messages` is a list of `{"role": ..., "content": ...}`. `EchoLLMAdapter` is an offline,
deterministic substitute that never performs a network call.

Attach your own carrier:

```python
from oaf import BaseEnvironmentAdapter

class MyPet(BaseEnvironmentAdapter):
    adapter_id = "my-pet"
    capabilities = ("text_in", "text_out", "expression")

    def send(self, intent):           # ExpressionIntent | ActionRequest
        self.render(intent.to_dict())
        return {"ok": True}
```

`receive(event)` is provided by the base class and forwards to the core.

Inject a raw protocol event:

```python
from oaf import Event

result = adapter.receive(Event(event_type="chat.message", source="my-platform",
                               session_id="user-42", payload={"text": "hello"}))
print(result.status, result.outputs)
```

Read packaged resources from a source checkout or an installed wheel:

```python
from oaf import resources
schema = resources.protocol_json("events", "event.schema.json")
personality = resources.blank_personality_data()
```

## Showcase

The architecture above did not start as a library. It started as the runtime of a single long-running character deployment; the framework is the part of that deployment which could be generalised and published. The control console below belongs to that original deployment and is **not** part of this package.

<img src="https://raw.githubusercontent.com/queemlacondonho056-ux/open-source-alchemy-framework/main/docs/showcase/console-redacted.jpg" width="760" alt="Control console of a long-running deployment">

Read against the layers above:

| Console panel | Where it sits in this framework |
|---|---|
| OpenClaw gateway · 2/2 channels running | an environment adapter — events in, intents out |
| 微信 / QQ | further adapters attached to the same soul core |
| 桌宠 · Live2D · Electron | the carrier adapter (desktop pet) |
| 记忆 · 171 entries | a persistent store behind the `memory` module |
| 双系统大脑 · 混合模式 | a policy choice made by that deployment, not part of the core contract |

The character name, bot identifier, bridge address and data volumes have been redacted; the deployment's own code and data stay private, consistent with the boundaries stated at the top of this document.

## Important distinctions

| Layer | What it means |
|---|---|
| Observed architecture | Patterns extracted from a private reference implementation; no private code copied |
| Generalized concept | Public vocabulary and principles |
| Public interface | Contracts in `protocols/`, `oaf/ports.py` and `docs/INTERFACES.md` |
| Mock implementation | `MockSoulCore` and minimal modules; for learning and tests |
| Reference runtime pieces | JSON/JSONL stores, context policy and decision policies; development references, not production services |
| Not implemented | Provider-specific real LLM integrations, social platform connectors, production databases, Live2D/3D/ROS2 control |

Nothing here claims that the mock has subjective experience, consciousness, autonomous self-modification, or the full capability of the private system.

## Documentation

- [CONCEPT.md](docs/CONCEPT.md) — the forge metaphor and design principles
- [GETTING_STARTED.md](docs/GETTING_STARTED.md) — install, run, resources
- [ARCHITECTURE.md](docs/ARCHITECTURE.md) — layers, flows and relationships
- [ENVIRONMENT_LAYERS.md](docs/ENVIRONMENT_LAYERS.md) — embodied / virtual-direct /
  social layers and channel coordination
- [TIMESTAMPS.md](docs/TIMESTAMPS.md) — RFC 3339 timestamp contract
- [INTERFACES.md](docs/INTERFACES.md) — event and module contracts
- [CORE_SPEC.md](docs/CORE_SPEC.md) — public soul-core contract
- [MODULE_GUIDE.md](docs/MODULE_GUIDE.md) — extending personality, memory and wishes
- [ENVIRONMENT_GUIDE.md](docs/ENVIRONMENT_GUIDE.md) — environment adapters
- [DEVELOPMENT_GUIDE.md](docs/DEVELOPMENT_GUIDE.md) — local development and testing
- [LONG_RUNNING.md](docs/LONG_RUNNING.md) — persistence, context, policies,
  continuity and migration
- [LICENSE](LICENSE) — Apache License 2.0
- [LICENSE_REVIEW.md](LICENSE_REVIEW.md) — license scope and copyright status

The implementation, license, security, test and original-project integrity review reports are published at the repository root for transparency. Phase-by-phase audit records that contain host-specific details are kept outside the public repository and are not part of the public package.

## Status

Version `1.2.0` adds the environment-layer / channel-coordinator contract and the
RFC 3339 timestamp contract described above. Version `1.1.0` added optional
long-running ports, reference persistence, context compaction,
autonomy/proactive policies, and continuity anchors.

Connectors themselves remain out of scope: the framework ships the contract, not
a WeChat, QQ or Bilibili client.

- License: Apache License 2.0.
- The current published release is `v1.2.0` on PyPI and GitHub (previous: `v1.1.0`).
- Real social connectors and physical-world control are out of scope.
- Every future release is reviewed by the project owner before publication.

## Safety boundary

This core package is in-process and offline. The optional `examples/custom_llm` adapter can make an HTTP request to an OpenAI-compatible endpoint when a developer deliberately configures it; its tests use a mock transport and no real key. Environment adapters are responsible for permissions, consent, rate limits and platform rules. For physical systems, a separate safety control layer is mandatory; a language model must never directly drive actuators.

## License status

The project code is licensed under the Apache License 2.0 (see [LICENSE](LICENSE)).
Copyright 2026 lu zheng.

Third-party assets are not included and are not automatically covered by this license. See [LICENSE_REVIEW.md](LICENSE_REVIEW.md).
