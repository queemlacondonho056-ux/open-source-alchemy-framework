# Getting Started

## 0. Install from PyPI

```powershell
python -m pip install open-source-alchemy-framework
python -c "import oaf; print(oaf.__version__)"
```

Expected: `1.1.0` or newer.

## 1. Work from source

```powershell
cd <path-to-cloned-repository>
$env:PYTHONDONTWRITEBYTECODE = "1"
python -B -m unittest discover -s tests -v
```

## 2. Run the minimal character

```powershell
python -B -m examples.minimal_character.run
```

Expected:

```text
[mock] Hello, alchemy framework.
state: running
modules: ['personality', 'memory', 'wishes']
```

## 3. Use packaged resources

Protocol schemas and the blank personality are available through `oaf.resources`:

```python
from oaf import resources

schema = resources.protocol_json("events", "event.schema.json")
personality = resources.blank_personality_data()
print(schema["title"])
print(personality["name"])
```

This works from a source checkout and from an installed wheel.

## 4. Replace a module

```python
from oaf import Module, MockSoulCore

class MyPersonality(Module):
    module_id = "my-personality"
    def contribute_context(self, core, session_id, user_text):
        return {"personality": {
            "name": "My Character",
            "identity": "A character I define.",
            "voice": "Natural and concise.",
        }}

core = MockSoulCore()
core.register_module(MyPersonality())
core.start()
print(core.build_context("local", "hello").personality)
core.shutdown()
```

## 5. Next examples

```powershell
python -B -m examples.custom_modules.run
python -B -m examples.custom_llm.run
python -B -m examples.custom_environment.run
python -B -m examples.multi_character.run
```

## 6. Security

Examples use fictional data and in-memory transports. They do not call real LLMs, social platforms, rendering engines or TTS services.
