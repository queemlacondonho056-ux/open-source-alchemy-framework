"""同步事件处理：去重、分发、模块异常隔离。"""

from __future__ import annotations

from typing import TYPE_CHECKING, Any

from ..protocols import ActionRequest, Event, EventResult, ExpressionIntent

if TYPE_CHECKING:
    from ..modules.base import Module
    from .soul_core import MockSoulCore


class EventProcessor:
    def __init__(self) -> None:
        self.seen: set[str] = set()

    def process(self, event: Event, modules: tuple["Module", ...],
                core: "MockSoulCore") -> EventResult:
        if event.event_id in self.seen:
            return EventResult(event_id=event.event_id, status="duplicate",
                               duplicate=True)
        self.seen.add(event.event_id)
        event.status = "processing"
        outputs: list[dict[str, Any]] = []
        errors: list[str] = []
        for module in modules:
            accepts = getattr(module, "accepts_event", None)
            if callable(accepts) and not accepts(event):
                continue
            try:
                result = module.on_event(core, event)
            except Exception as exc:  # noqa: BLE001 - isolate module failure
                errors.append(f"{module.module_id}: {exc}")
                continue
            if result is None:
                continue
            if isinstance(result, (ExpressionIntent, ActionRequest)):
                outputs.append(result.to_dict())
            elif isinstance(result, dict):
                outputs.append(result)
            elif isinstance(result, list):
                outputs.extend(item.to_dict() if hasattr(item, "to_dict") else item
                               for item in result)
        if errors:
            event.status = "failed"
            event.error = "; ".join(errors)
            return EventResult(event_id=event.event_id, status="failed",
                               outputs=outputs, error=event.error)
        event.status = "processed"
        return EventResult(event_id=event.event_id, status="processed", outputs=outputs)
