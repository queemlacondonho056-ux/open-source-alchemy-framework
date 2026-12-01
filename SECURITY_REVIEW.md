# Security Review

## 1. Scope

This review covers the code and documentation in this repository:

```text
open-source-alchemy-framework/
```

It does not cover the private reference project, its credentials, its runtime state, or any real platform integration.

## 2. Data boundary

The public package contains:

- protocol dataclasses;
- a mock core;
- blank/minimal modules;
- local/mock adapters;
- documentation;
- fictional tests.

It does not contain:

- real user conversations;
- private personality content;
- real memories, wishes or affect state;
- account credentials, cookies, tokens or API keys;
- proprietary Live2D, 3D or voice assets;
- platform automation code;
- private logs or databases.

## 3. Network and credentials

Core framework:

- the `oaf` package contains no HTTP client, socket listener, WebSocket
  client, LLM SDK, telemetry or remote logging;
- `EchoLLMAdapter` is offline and deterministic;
- the core does not read credentials from environment variables;
- core tests use no network.

Optional example:

- `examples/custom_llm/adapter.py` provides an optional OpenAI-compatible
  adapter;
- when a developer deliberately configures it without a mock transport, it
  can use `urllib.request` to contact an external HTTP endpoint;
- its tests use a mock transport, no real key and no network request;
- the example is not part of the installed core wheel.

External developers:

- any real model service, social connector, SDK or platform adapter they add
  has its own network, credential and privacy risk;
- credentials must be supplied by the developer, never committed to this
  repository;
- the model service must not be treated as an authorization boundary.

A developer adding a real LLM or platform adapter must add credential handling
and review it separately.

## 4. Threat model

| Threat | Current status | Mitigation / requirement |
|---|---|---|
| Malicious module in-process | Not sandboxed | Treat modules as trusted code; use process isolation for untrusted modules |
| Prompt injection from environment | Adapter/core do not sanitize | Adapter must validate; model must not be treated as an authorization boundary |
| Unsafe action | `SafetyPolicy` default-deny | Domain policy + human approval + external safety controller |
| Secret leakage in logs | No logging of secrets | Redact at adapter; never log full provider responses |
| Path traversal | Not applicable to core | Adapters must validate file paths if added |
| Denial of service | Unbounded in-memory queues possible | Add bounds/backpressure in production |
| Supply chain | No third-party dependencies | Keep it that way or review every dependency |
| Private data import | Not present | Review before extracting any module from a private system |

## 5. Action safety

`SafetyPolicy` is a policy primitive. It is **not** a sandbox.

The mock default:

- allows `expression`;
- denies unknown actions;
- denies `shell`;
- can require approval.

A real implementation must add:

- per-environment permissions;
- user consent;
- action budgets;
- human confirmation for irreversible actions;
- audit trails;
- kill switches;
- separate physical safety layers.

## 6. Physical-world boundary

The framework does not implement robot control.

For ROS2 or any physical system:

- the LLM must not directly command actuators;
- a separate safety controller must enforce limits, watchdogs and emergency stop;
- simulation and hardware-in-the-loop tests are mandatory;
- network-facing control must be authenticated and segmented.

## 7. Privacy design guidance

If you add memory or environment adapters:

- collect the minimum data necessary;
- document retention and deletion;
- support export/delete;
- encrypt at rest where appropriate;
- separate public and private sessions;
- never put private memory in a public prompt by default;
- treat screenshots, voice and video as sensitive.

## 8. Desktop pet boundary

`DesktopPetAdapter` and `MockDesktopPetAdapter` are protocol-only in this review:

- no filesystem access;
- no network access;
- no audio playback;
- no TTS engine;
- no Live2D/3D model loading;
- no image or audio assets;
- no credentials.

The mock simulates playback states, visemes and action feedback in memory.

`ActionRequest` still uses `SafetyPolicy`; unknown actions are denied by default. This is not a sandbox for untrusted carrier code. A real desktop pet must validate renderer inputs and must not execute arbitrary files or shell commands.

## 9. Isolation of the reference project

This repository was created outside the private reference project. The original project was not used as a runtime dependency.

The public tests include a check that no source/doc file contains the private project path or private character name. This is a coarse guard, not a complete data-loss-prevention system.

## 10. Known limitations

- No authentication or authorization layer.
- No multi-tenant isolation.
- No sandbox for Python modules.
- No production-grade rate limiting.
- No encryption.
- No audit log.
- No platform compliance review.
- No provider-specific production integration review.

## 11. Release condition

Do not publish until:

1. the owner reviews all files;
2. the Apache-2.0 license remains current and reviewed;
3. a secret scan is run on the final tree;
4. third-party assets are reviewed;
5. the test report is current;
6. the public claims match the actual implementation.

This review is a design-stage review, not a certification.
