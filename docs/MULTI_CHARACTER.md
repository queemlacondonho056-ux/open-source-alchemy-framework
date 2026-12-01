# Multi-Character

## 1. Goal

Run two different characters in one Python process without sharing module state.

The framework's `MockSoulCore` has no process-global character registry. Each instance owns its own module registry, event processor, context and status collector.

## 2. Example

```text
examples/multi_character/
```

Character A and Character B each get:

- separate `MockSoulCore`;
- separate personality, memory and wish instances;
- separate LLM adapter instance;
- separate environment adapter;
- separate event stream.

```powershell
python -B -m examples.multi_character.run
```

## 3. Isolation rules

- Never use module-level mutable state for character data.
- Never share one memory object between characters.
- Never assume one global `self` or one global session store.
- Use a separate session namespace per character.
- Stop one core without stopping the other.

## 4. What is not proven

The example proves in-process object isolation. It does not prove:

- multi-tenant network isolation;
- distributed consistency;
- authentication;
- persistence isolation across machines;
- production concurrency.

Those require a separate deployment design.

## 5. Test expectations

See `tests/test_extensibility.py` for:

- independent module instances;
- memory isolation;
- wish isolation;
- event isolation;
- LLM/environment separation;
- stopping one core without stopping the other.
