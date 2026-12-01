# Developer Guide

## 1. What you can extend

The public framework has five extension points:

```text
SoulCore        lifecycle / event / context coordination
Modules         personality, memory, wishes
LLMAdapter      your model or model gateway
Environment     chat, desktop pet, game, web, robot
Resources       protocol schemas and templates
```

The included `MockSoulCore` is a reference implementation. A production implementation must satisfy the same contract; it may be centralized or distributed.

## 2. Core rule

Do not modify `oaf/core/` to add a character feature.

If an extension requires changing core coordination, stop and report:

1. where the boundary fails;
2. a reproduction;
3. expected behavior;
4. minimal proposed change;
5. whether it affects SoulCore.

## 3. Extension workflow

1. Choose the module or adapter slot.
2. Implement its public methods.
3. Register before `core.start()`.
4. Build context and inspect it.
5. Send a synthetic event.
6. Test error and stop behavior.
7. Keep data fictional and free of credentials.

## 4. Package resources

Use:

```python
from oaf import resources
schema = resources.protocol_json("index", "event.schema.json")
template = resources.blank_personality_data()
```

Do not depend on the current working directory. Do not duplicate schemas inside another package.

## 5. Examples

```text
examples/minimal_character       baseline
examples/custom_modules          external personality/memory/wishes
examples/custom_llm              OpenAI-compatible adapter with mock transport
examples/custom_environment      custom carrier
examples/multi_character         two isolated characters in one process
```

## 6. Testing

```powershell
$env:PYTHONDONTWRITEBYTECODE = "1"
python -B -m unittest discover -s tests -v
```

Tests must be offline and deterministic. Mock transports should be used for LLM and environment examples.
