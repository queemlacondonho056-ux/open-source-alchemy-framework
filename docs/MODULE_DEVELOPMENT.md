# Module Development

## 1. Module contract

A module implements:

```python
class Module:
    module_id: str
    capabilities: tuple[str, ...]
    def on_start(self, core): ...
    def on_stop(self, core): ...
    def accepts_event(self, event) -> bool: ...
    def on_event(self, core, event): ...
    def contribute_context(self, core, session_id, user_text) -> dict: ...
    def tick(self, core): ...
    def status(self) -> dict: ...
```

Register it before `core.start()`:

```python
core.register_module(MyModule())
```

Duplicate `module_id` values are rejected.

## 2. Personality module

Return:

```python
{"personality": {"name": ..., "identity": ..., "voice": ...,
                 "values": [...], "boundaries": [...]}}
```

Do not include a private character's real profile.

## 3. Memory module

Return:

```python
{"memories": [{"text": "...", "tags": [...], "importance": 0.5}]}
```

A developer memory implementation owns persistence, retrieval, deletion and privacy. The public `InMemoryMemoryModule` is only a test double.

## 4. Wish module

Return:

```python
{"wishes": [{"title": "...", "priority": 0.5, "urgency": 0.5}]}
```

The public `SimpleWishModule` is only a minimal example.

## 5. Replacement example

See:

```text
examples/custom_modules/
```

It implements all three roles externally and registers them without changing `oaf/core/`.

## 6. Failure rules

- Raise from `on_start` for module startup failure.
- Raise from `on_event` for event failure.
- Other modules continue; the error is recorded.
- Do not silently swallow errors.
- Do not execute irreversible actions from a module without policy/approval.

## 7. Timestamp rule

A new module does not define its own clock format. Use `oaf.time.utcnow()` for
new values, normalize imported values with `normalize_timestamp()`, and sort
with `timestamp_key()`. A naive `datetime.now().isoformat()` is not accepted.
See [TIMESTAMPS.md](TIMESTAMPS.md).
