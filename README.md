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

## Developer entry points

```text
examples/custom_modules/       replace personality, memory and wishes
examples/custom_llm/           OpenAI-compatible adapter with a mock transport
examples/custom_environment/   custom carrier and capability lifecycle
examples/multi_character/      two isolated characters in one process
```

Docs:

- [GETTING_STARTED.md](docs/GETTING_STARTED.md)
- [DEVELOPER_GUIDE.md](docs/DEVELOPER_GUIDE.md)
- [MODULE_DEVELOPMENT.md](docs/MODULE_DEVELOPMENT.md)
- [LLM_INTEGRATION.md](docs/LLM_INTEGRATION.md)
- [ENVIRONMENT_ADAPTER.md](docs/ENVIRONMENT_ADAPTER.md)
- [MULTI_CHARACTER.md](docs/MULTI_CHARACTER.md)

The package version is `1.0.0`; the release label is `v1.0.0`.

## Repository map

```text
docs/                 architecture, concept, interface, extension guides
protocols/            JSON Schema contracts
oaf/                  public package
  core/               lifecycle, coordination, event processing, status, mock core
  modules/            module base, blank personality, minimal memory/wishes, LLM adapter
  adapters/           environment base, local chat, mock environment, desktop pet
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

## Important distinctions

| Layer | What it means |
|---|---|
| Observed architecture | Patterns extracted from a private reference implementation; no private code copied |
| Generalized concept | Public vocabulary and principles |
| Public interface | Contracts in `protocols/` and `docs/INTERFACES.md` |
| Mock implementation | `MockSoulCore` and minimal modules; for learning and tests |
| Not implemented | Provider-specific real LLM integrations, social platforms, production memory, Live2D/3D/ROS2 control |

Nothing here claims that the mock has subjective experience, consciousness, autonomous self-modification, or the full capability of the private system.

## Documentation

- [CONCEPT.md](docs/CONCEPT.md) — the forge metaphor and design principles
- [GETTING_STARTED.md](docs/GETTING_STARTED.md) — install, run, resources
- [ARCHITECTURE.md](docs/ARCHITECTURE.md) — layers, flows and relationships
- [INTERFACES.md](docs/INTERFACES.md) — event and module contracts
- [CORE_SPEC.md](docs/CORE_SPEC.md) — public soul-core contract
- [MODULE_GUIDE.md](docs/MODULE_GUIDE.md) — extending personality, memory and wishes
- [ENVIRONMENT_GUIDE.md](docs/ENVIRONMENT_GUIDE.md) — environment adapters
- [DEVELOPMENT_GUIDE.md](docs/DEVELOPMENT_GUIDE.md) — local development and testing
- [LICENSE](LICENSE) — Apache License 2.0
- [LICENSE_REVIEW.md](LICENSE_REVIEW.md) — license scope and copyright status

Internal audit records such as the implementation, security, test and original-project integrity reports are maintained outside the public repository. They remain available for the owner's release review but are not part of the public package.

## Status

Version `1.0.0` is the release-freeze candidate, not a public release.

- License: Apache License 2.0.
- No GitHub upload, remote repository or deployment is authorized.
- Real social connectors and physical-world control are out of scope.
- The framework must be reviewed by the project owner before publication.

## Safety boundary

This core package is in-process and offline. The optional `examples/custom_llm` adapter can make an HTTP request to an OpenAI-compatible endpoint when a developer deliberately configures it; its tests use a mock transport and no real key. Environment adapters are responsible for permissions, consent, rate limits and platform rules. For physical systems, a separate safety control layer is mandatory; a language model must never directly drive actuators.

## License status

The project code is licensed under the Apache License 2.0 (see [LICENSE](LICENSE)).
Copyright 2026 lu zheng.

Third-party assets are not included and are not automatically covered by this license. See [LICENSE_REVIEW.md](LICENSE_REVIEW.md).
