# LLM Integration

## 1. Interface

`oaf.modules.llm.LLMAdapter` is a minimal structural contract:

```python
class LLMAdapter:
    adapter_id: str
    def complete(self, messages, **kwargs) -> str: ...
```

`BaseLLMAdapter` is an optional convenience base class.

Input:

```python
[
  {"role": "system", "content": "..."},
  {"role": "user", "content": "..."}
]
```

Output:

```text
plain response text
```

The adapter is not responsible for character state, memory or environment delivery.

## 2. Custom adapter

See:

```text
examples/custom_llm/adapter.py
```

The reference adapter uses an OpenAI-compatible request shape:

```text
POST {base_url}/chat/completions
```

It supports:

- configurable model;
- configurable base URL;
- API key from an environment variable;
- timeout;
- a `transport` seam for offline tests;
- explicit `LLMAdapterError`.

## 3. Security rules

Never put a real key in source, tests, docs or examples.

Use:

```powershell
$env:OPENAI_API_KEY = "your-own-key"
```

or another environment variable selected by `api_key_env`.

No test in this repository makes a network request.

## 4. Compatibility

The example is OpenAI-compatible only. It does not claim native support for every provider. For another provider, implement `complete()` or add a provider-specific adapter.

## 5. Error handling

The example raises `LLMAdapterError` for:

- missing key when no mock transport is supplied;
- timeout;
- HTTP/URL errors;
- malformed response;
- missing choices/content.

The caller should decide whether to retry, degrade or enqueue.
