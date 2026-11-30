"""本地聊天适配器：无网络、无真实账号的示例。"""

from __future__ import annotations

from typing import Any

from ..protocols import Event, ExpressionIntent
from ..modules.llm import LLMAdapter
from .base import BaseEnvironmentAdapter


class LocalChatAdapter(BaseEnvironmentAdapter):
    adapter_id = "local-chat"
    capabilities = ("text_in", "text_out", "session")

    def __init__(self, core: Any, llm: LLMAdapter) -> None:
        super().__init__(core)
        self.llm = llm
        self.sent: list[dict[str, Any]] = []

    def send_text(self, text: str, session_id: str = "local") -> ExpressionIntent:
        if not self.started:
            raise RuntimeError("call start() first")
        event = Event(
            event_type="environment.message",
            source=self.adapter_id,
            target="soul",
            session_id=session_id,
            payload={"text": text},
        )
        self.receive(event)
        bundle = self.core.build_context(session_id, text)
        messages = [
            {"role": "system", "content": bundle.system_prompt()},
            {"role": "user", "content": text},
        ]
        reply = self.llm.complete(messages)
        intent = ExpressionIntent(text=reply, session_id=session_id,
                                  metadata={"adapter": self.adapter_id})
        self.core.deliver(intent)
        self.send(intent)
        return intent

    def send(self, intent: ExpressionIntent) -> dict[str, Any]:
        payload = intent.to_dict()
        self.sent.append(payload)
        return payload
