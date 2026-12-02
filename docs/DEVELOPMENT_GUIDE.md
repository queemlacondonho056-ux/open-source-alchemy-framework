# Development Guide

## 1. Requirements

- Python 3.12 or newer;
- no third-party runtime dependencies;
- optional: a virtual environment inside this project only.

Do not install packages globally for this project.

## 2. Run

From the project root:

```powershell
python -m examples.minimal_character.run
python -m unittest discover -s tests -v
```

The example is offline. It uses `EchoLLMAdapter` and fictional data.

## 3. Layout

```text
oaf/protocols.py          shared dataclasses
oaf/core/                 lifecycle, registry, events, status, mock core
oaf/modules/              module base, personality, memory, wishes, LLM
oaf/adapters/             environment base, local chat, mock environment, desktop pet
protocols/                JSON Schemas
docs/                     design and extension docs
examples/minimal_character/
tests/
```

## 4. Rules

- Standard library first.
- No real network calls in tests.
- No real credentials.
- No private character data.
- No platform automation in this repository.
- No hidden global state.
- Every module failure must be observable.
- Every event must carry an id.
- New public behavior needs a test and a doc update.

## 5. Add a module

1. Subclass `Module`.
2. Choose a unique `module_id`.
3. Implement lifecycle/context/status.
4. Register before `start()`.
5. Test independently and with the core.
6. Add a short guide entry if it is a reusable extension.

## 6. Add an adapter

1. Subclass `BaseEnvironmentAdapter`.
2. Declare capabilities.
3. Implement `send()`.
4. Validate input before creating an `Event`.
5. Define permission and error mapping.
6. Add offline tests with a mock transport.
7. Do not add real credentials to fixtures.

## 7. Test strategy

At minimum:

- lifecycle;
- duplicate events;
- module isolation;
- context assembly;
- delivery policy;
- adapter I/O;
- desktop pet speech/playback/viseme and capability discovery;
- runtime validation of protocol objects;
- playback state transitions and viseme sequence guards;
- AdapterStatus and EventResult;
- blank personality validation;
- independent execution;
- forbidden private path check.

Tests must be deterministic and offline.

## 8. Versioning and maturity

- The current Python package release is `1.0.1`.
- The supported runtime is Python 3.12 or newer.
- The public core interfaces and protocols are defined and covered by the
  independent test suite.
- External environment adapters have different maturity levels. The included
  desktop, local-chat and mock adapters are interface-level examples, not
  production renderers, platform connectors or robot controllers.
- A Mock implementation is not a real device implementation and must not be
  described as production-ready.
- Protocol changes need a version bump and migration note.
- Do not silently change a schema.
- Keep public dataclasses backward-compatible within a release line where possible.

## 9. Packaging

`pyproject.toml` uses setuptools and declares no dependencies. The package can be installed locally with:

```powershell
python -m pip install -e .
```

Only do this inside a project-local virtual environment.

## 10. Publication checklist

Before any public release:

- [ ] license selected and reviewed;
- [ ] no private data or credentials;
- [ ] no original-project path dependency;
- [ ] tests pass independently;
- [ ] security review updated;
- [ ] screenshots/logs redacted;
- [ ] third-party assets reviewed;
- [ ] public claims match actual implementation;
- [ ] human owner approval.

No remote repository, upload or deployment is authorized by this project.
