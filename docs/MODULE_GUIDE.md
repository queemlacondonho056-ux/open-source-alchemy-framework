# Module Guide

## 1. What a module is

A module is a replaceable contributor to the whole. It is not required to be a “sub-agent”, a service, or a plugin in a particular framework.

A module can:

- own state;
- handle events;
- contribute context;
- report status;
- be started/stopped;
- fail without crashing every other module.

A module cannot silently bypass the core's lifecycle or safety policy.

## 2. Minimal module

```python
from oaf.modules.base import Module

class MyModule(Module):
    module_id = "my-module"
    capabilities = ("example",)

    def on_start(self, core):
        ...

    def contribute_context(self, core, session_id, user_text):
        return {"shared": {"my_value": 42}}
```

Register before start:

```python
core = MockSoulCore()
core.register_module(MyModule())
core.start()
```

## 3. Personality module

`BlankPersonalityModule` loads a developer-supplied JSON file.

Required fields:

```text
name
identity
voice
```

Optional:

```text
values
boundaries
style_examples
metadata
```

The template at `templates/blank_personality/personality.json` is intentionally empty of any finished persona. Developers must write their own.

Do not ship a private character profile by copying it into this framework.

## 4. Memory module

The public `InMemoryMemoryModule` is a **test double**:

- stores records in a list;
- does simple term/tag matching;
- contributes top matches.

It does not implement:

- persistence;
- embeddings;
- forgetting curves;
- consolidation;
- conflict resolution;
- privacy policy;
- cross-process sync.

To replace it, implement the `Module` contract with the same `module_id` in a fresh assembly. The core does not need modification.

Design questions for a real memory module:

- what is a durable record?
- what is retrieval scored on?
- when is an old record superseded?
- who can read or delete it?
- how is consent recorded?
- how does compaction differ from forgetting?

## 5. Wish module

The public `SimpleWishModule` is a **test double**:

- holds records;
- exposes active/ranked wishes;
- accepts progress feedback.

It does not implement:

- autonomous wish generation;
- daily gates;
- conflict resolution;
- safety approval;
- planning.

A real implementation should define where a wish comes from and why it should be acted on.

## 6. LLM adapter

```python
class MyLLM:
    adapter_id = "my-llm"
    def complete(self, messages, **kwargs):
        ...
```

The public `EchoLLMAdapter` is offline and deterministic. No real API is called by this repository.

A real adapter must handle:

- credentials outside source control;
- timeout/retry;
- streaming or non-streaming;
- token limits;
- provider errors;
- content policy;
- logging redaction.

## 7. Replacement rules

To replace a module:

1. keep the module contract;
2. keep `module_id` if it occupies the same slot;
3. declare capabilities honestly;
4. test it independently;
5. test it with the core;
6. verify no other module imports its private internals.

The core has no `if module is memory` branch. If your replacement requires a core change, the boundary is probably wrong.

## 8. Failure handling

- Raise from `on_start` to signal a module start failure; the registry records it.
- Raise from `on_event` to signal event failure; other modules continue.
- Raise from `contribute_context` to signal context failure; the bundle omits that contribution.
- Raise from `tick` to signal maintenance failure.
- Do not swallow errors silently.

## 9. Testing a module

Use fictional data only. Test:

- registration;
- start/stop;
- context contribution;
- event handling;
- duplicate events;
- failure isolation;
- status output;
- replacement with another implementation.

## 10. Private data boundary

Modules must not include:

- real user memories;
- private character profiles;
- account credentials;
- access tokens;
- platform cookies;
- unredacted logs;
- proprietary assets.

If a module is extracted from a private system, rewrite the interface and replace data with fixtures.
