"""Run a custom LLM adapter with an in-memory transport; no network is used."""

from __future__ import annotations

from .adapter import OpenAICompatibleAdapter


def main() -> int:
    def transport(url, headers, payload, timeout):
        return {"choices": [{"message": {"content": "[demo-llm] custom reply"}}]}

    adapter = OpenAICompatibleAdapter(
        model="demo-model", base_url="https://example.invalid/v1",
        transport=transport)
    print(adapter.complete([{"role": "user", "content": "hello"}]))
    print("adapter:", adapter.adapter_id)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
