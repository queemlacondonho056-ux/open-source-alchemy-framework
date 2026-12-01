"""LLM 适配器：调用者自行替换为真实模型。"""

from __future__ import annotations

from typing import Any, Protocol


class LLMAdapter(Protocol):
    adapter_id: str

    def complete(self, messages: list[dict[str, Any]], **kwargs: Any) -> str:
        ...


class BaseLLMAdapter:
    """Small optional base class for developer adapters."""

    adapter_id = "llm"
    capabilities: tuple[str, ...] = ("chat",)

    def complete(self, messages: list[dict[str, Any]], **kwargs: Any) -> str:
        raise NotImplementedError("LLM adapter must implement complete()")


class EchoLLMAdapter(BaseLLMAdapter):
    """离线、确定性的测试适配器；绝不发网络请求。"""

    adapter_id = "echo"

    def complete(self, messages: list[dict[str, Any]], **kwargs: Any) -> str:
        last_user = ""
        for message in reversed(messages):
            if message.get("role") == "user":
                last_user = str(message.get("content", ""))
                break
        return f"[mock] {last_user}".strip()
