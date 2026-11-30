"""环境适配器基类：把环境差异挡在核心之外。"""

from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Any

from ..protocols import Event, EventResult, ExpressionIntent


class BaseEnvironmentAdapter(ABC):
    adapter_id = "environment"
    capabilities: tuple[str, ...] = ("text_in", "text_out")

    def __init__(self, core: Any = None) -> None:
        self.core = core
        self.started = False

    def start(self, core: Any | None = None) -> None:
        if core is not None:
            self.core = core
        if self.core is None:
            raise RuntimeError("environment adapter needs a core")
        self.started = True

    def stop(self) -> None:
        self.started = False

    def health(self) -> dict[str, Any]:
        return {"adapter_id": self.adapter_id, "started": self.started,
                "capabilities": list(self.capabilities)}

    @abstractmethod
    def send(self, intent: ExpressionIntent) -> dict[str, Any]:
        ...

    def receive(self, event: Event) -> EventResult:
        if self.core is None:
            raise RuntimeError("environment adapter is not attached")
        return self.core.receive_event(event)
