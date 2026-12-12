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

- The current Python package version is `1.2.0`.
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

### 10.1 Release order

The tag must be created **after** the SHA-256 allowlist commit is on `main`.
GitHub Actions runs the workflow file from the tagged commit, so a tag created
first makes `release: published` fail the allowlist check within seconds — the
failure is the fail-closed gate working correctly, not a bug.

```text
1. bump the version (pyproject.toml, oaf/__init__.py, docs, README)
2. commit and push
3. build:  python -m build --no-isolation --outdir .local-security\dist
4. record the size and SHA-256 of both artifacts
5. add them to the ALLOW map in .github/workflows/publish.yml
6. commit and push the allowlist
7. git tag -a vX.Y.Z -m "..."   then   git push origin refs/tags/vX.Y.Z
8. create the GitHub Release and attach the wheel and the sdist
9. the release event triggers the OIDC publish workflow automatically
```

If step 7 happens before step 6, wait for the failed run, then trigger
`workflow_dispatch` with the same tag — do not move the tag.

### 10.2 Attaching artifacts on Windows

Artifacts built into `.local-security\dist\` may carry an ACL that does not
include `Authenticated Users`. `Get-FileHash` still works in PowerShell, but the
browser file picker fails with "you do not have permission to open this file",
and dragging the file onto the Release page fails the same way.

Grant read access to the two files before uploading:

```powershell
icacls "<path to artifact>" /grant "*S-1-5-11:(R)"
```

`*S-1-5-11` is `Authenticated Users`, written as a SID so the command does not
depend on the localized group name. Revoke it once the upload is done:

```powershell
icacls "<path to artifact>" /remove "*S-1-5-11"
```

Releases are published from tagged commits through the OIDC workflow in
`.github/workflows/publish.yml`; every release still requires explicit owner
approval before the tag is pushed.
