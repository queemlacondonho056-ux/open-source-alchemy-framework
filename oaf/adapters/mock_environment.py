"""Mock 环境：只记录输入输出，方便测试和协议演示。"""

from __future__ import annotations

from typing import Any

from ..protocols import Event, ExpressionIntent
from .base import BaseEnvironmentAdapter


class MockEnvironmentAdapter(BaseEnvironmentAdapter):
    adapter_id = "mock-environment"
    capabilities = ("text_in", "text_out", "event_capture")

    def __init__(self, core: Any = None) -> None:
        super().__init__(core)
        self.outbound: list[dict[str, Any]] = []

    def emit(self, text: str, session_id: str = "mock") -> Any:
        event = Event(event_type="environment.message", source=self.adapter_id,
                     session_id=session_id, payload={"text": text})
        return self.receive(event)

    def send(self, intent: ExpressionIntent) -> dict[str, Any]:
        payload = intent.to_dict()
        self.outbound.append(payload)
        return payload
