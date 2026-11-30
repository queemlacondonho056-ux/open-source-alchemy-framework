# Core Specification

## 1. What this document specifies

The public **SoulCore contract** and the behavior of `MockSoulCore`.

It does not specify the private soul core. The private system may be centralized, modular or distributed; this document does not claim equivalence.

## 2. The contract

```python
class SoulCore:
    def init(self) -> None: ...
    def start(self) -> None: ...
    def tick(self) -> StateSnapshot: ...
    def shutdown(self) -> None: ...
    def register_module(self, module) -> None: ...
    def receive_event(self, event: Event) -> EventResult: ...
    def build_context(self, session_id: str, user_text: str) -> ContextBundle: ...
    def deliver(self, intent) -> DeliveryReceipt: ...
    def status(self) -> StateSnapshot: ...
```

## 3. State machine

```text
created
  │ init
  ▼
initialized
  │ start
  ▼
starting
  │ modules started
  ▼
running ──tick/receive_event/build_context/deliver──▶ running
  │ shutdown
  ▼
stopping
  │ modules stopped
  ▼
stopped
```

`failed` is available for explicit fatal reporting. Module failures are normally collected in `errors`, not promoted to a core crash.

## 4. Lifecycle semantics

### `init()`

- from `created` → `initialized`;
- from running/stopping is invalid;
- does not start modules.

### `start()`

- calls `init()` if still `created`;
- sets `starting`;
- clears previous registry errors;
- starts each registered module in registration order;
- records module start failures;
- sets `running` even if one module failed, provided the core itself is viable;
- calling `start()` while running is a no-op.

### `tick()`

- only in `running`;
- invokes each module's `tick`;
- collects module errors;
- returns a new `StateSnapshot`.

### `shutdown()`

- idempotent;
- stops modules in reverse order;
- records stop failures;
- sets `stopped`;
- a stopped core cannot be restarted; create a new one.

## 5. Module registration

Rules:

- before `start()`;
- unique `module_id`;
- required methods present;
- deterministic order = registration order;
- no dynamic mutation while running in the mock.

A production implementation may allow hot-plug, but must define synchronization and event ordering.

## 6. Event processing

`receive_event()`:

1. requires `running`;
2. records the last event;
3. checks `event_id` against the seen set;
4. sets `status=processing`;
5. dispatches to modules that accept the event;
6. collects outputs;
7. sets `processed` or `failed`;
8. records event failure in core errors.

Duplicate events return `status=duplicate` and are not dispatched.

The in-memory seen set is intentionally simple. Production implementations should persist or bound it and define eviction semantics.

## 7. Context assembly

`build_context()`:

- requires `initialized` or `running`;
- calls `contribute_context()` on every module;
- merges `personality` as a mapping;
- concatenates `memories` and `wishes`;
- puts other keys into `shared`;
- returns `ContextBundle`.

The core does not choose a model or prompt format. `ContextBundle.system_prompt()` is a minimal reference only.

## 8. Delivery

`deliver()` accepts:

- `ExpressionIntent`: recorded and accepted;
- `ActionRequest`: checked by `SafetyPolicy`.

A denied action returns `delivered=False` with a reason; it raises no exception.

The mock records deliveries in memory. A real environment adapter is responsible for external delivery.

## 9. Status

`StateSnapshot` contains:

- state;
- monotonically increasing snapshot version;
- timestamp;
- module statuses;
- errors;
- metadata.

`status()` must be safe to call while running and should not mutate domain state.

## 10. Safety boundary

The public mock is intentionally conservative:

- unknown actions denied;
- `shell` denied by default;
- actions require explicit allowlisting;
- approval-required actions need `approved=True`.

This is a **policy primitive**, not a sandbox. It does not constrain a malicious module running in the same process.

## 11. Distributed implementations

A distributed soul may implement the same contract with RPC. It must add:

- durable event deduplication;
- owner election or single-writer rules;
- retries/timeouts;
- ordering guarantees per session;
- health and backpressure;
- observable failure states.

A message bus alone does not satisfy the soul definition; the whole-enabling lifecycle and feedback still need an owner.

## 12. Limits of the mock

The mock does not have:

- consciousness;
- subjective experience;
- autonomous self-modification;
- self-training;
- production memory;
- real environment networking;
- a full task scheduler;
- a full private soul implementation.

It exists to make the contract executable.
