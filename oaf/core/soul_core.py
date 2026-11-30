"""灵魂核心公开抽象 + 最小 Mock 实现。

公开的 SoulCore 只描述运行契约。MockSoulCore 是协议演示器，
不是任何私有角色的真实灵魂核心，也不声称具备意识。
"""

from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Any

from ..protocols import (
    ActionRequest, ContextBundle, DeliveryReceipt, Event, EventResult,
    ExpressionIntent, SafetyPolicy, StateSnapshot,
)
from .coordination import ModuleRegistry
from .event_processing import EventProcessor
from .lifecycle import LifecycleState
from .status import StatusCollector


class SoulCore(ABC):
    """让各模块协同运行的生命周期与协调契约。"""

    @abstractmethod
    def init(self) -> None: ...

    @abstractmethod
    def start(self) -> None: ...

    @abstractmethod
    def tick(self) -> StateSnapshot: ...

    @abstractmethod
    def shutdown(self) -> None: ...

    @abstractmethod
    def register_module(self, module: Any) -> None: ...

    @abstractmethod
    def receive_event(self, event: Event) -> EventResult: ...

    @abstractmethod
    def build_context(self, session_id: str, user_text: str) -> ContextBundle: ...

    @abstractmethod
    def deliver(self, intent: ExpressionIntent | ActionRequest) -> DeliveryReceipt: ...

    @abstractmethod
    def status(self) -> StateSnapshot: ...


class MockSoulCore(SoulCore):
    """只展示公开接口如何协作，不包含私有实现。"""

    def __init__(self, name: str = "mock-soul",
                 policy: SafetyPolicy | None = None) -> None:
        self.name = name
        self.policy = policy or SafetyPolicy(
            allowed_actions=["expression"], default_allow=False)
        self.registry = ModuleRegistry()
        self.events = EventProcessor()
        self.collector = StatusCollector()
        self._state = LifecycleState.CREATED
        self.errors: list[str] = []
        self.delivered: list[dict[str, Any]] = []
        self.last_event: Event | None = None

    @property
    def state(self) -> str:
        return self._state.value

    def init(self) -> None:
        if self._state in (LifecycleState.RUNNING, LifecycleState.STOPPING):
            raise RuntimeError("cannot init while running")
        self._state = LifecycleState.INITIALIZED

    def start(self) -> None:
        if self._state is LifecycleState.RUNNING:
            return
        if self._state in (LifecycleState.STOPPING, LifecycleState.STOPPED):
            raise RuntimeError("cannot restart a stopped core; create a new instance")
        if self._state is LifecycleState.CREATED:
            self.init()
        self._state = LifecycleState.STARTING
        self.errors.clear()
        self.registry.errors.clear()
        self.registry.start_all(self)
        self.errors.extend(self.registry.errors)
        self._state = LifecycleState.RUNNING

    def tick(self) -> StateSnapshot:
        if self._state is not LifecycleState.RUNNING:
            raise RuntimeError("tick requires running state")
        errors = self.registry.tick_all(self)
        self.errors.extend(errors)
        return self.status()

    def shutdown(self) -> None:
        if self._state in (LifecycleState.STOPPED, LifecycleState.CREATED,
                           LifecycleState.INITIALIZED):
            self._state = LifecycleState.STOPPED
            return
        self._state = LifecycleState.STOPPING
        self.registry.errors.clear()
        self.registry.stop_all(self)
        self.errors.extend(self.registry.errors)
        self._state = LifecycleState.STOPPED

    def register_module(self, module: Any) -> None:
        if self._state in (LifecycleState.RUNNING, LifecycleState.STARTING,
                           LifecycleState.STOPPING):
            raise RuntimeError("register modules before start()")
        self.registry.register(module)

    def receive_event(self, event: Event) -> EventResult:
        if self._state is not LifecycleState.RUNNING:
            raise RuntimeError("receive_event requires running state")
        self.last_event = event
        result = self.events.process(event, self.registry.all(), self)
        if result.error:
            self.errors.append(f"event {event.event_id}: {result.error}")
        return result

    def build_context(self, session_id: str, user_text: str) -> ContextBundle:
        if self._state not in (LifecycleState.RUNNING, LifecycleState.INITIALIZED):
            raise RuntimeError("build_context requires initialized or running state")
        bundle = ContextBundle(session_id=session_id, user_text=user_text)
        for module in self.registry.all():
            try:
                contribution = module.contribute_context(self, session_id, user_text)
            except Exception as exc:  # noqa: BLE001 - isolate module failure
                self.errors.append(f"{module.module_id}.context: {exc}")
                continue
            if not isinstance(contribution, dict):
                continue
            if isinstance(contribution.get("personality"), dict):
                bundle.personality.update(contribution["personality"])
            if isinstance(contribution.get("memories"), list):
                bundle.memories.extend(contribution["memories"])
            if isinstance(contribution.get("wishes"), list):
                bundle.wishes.extend(contribution["wishes"])
            for key, value in contribution.items():
                if key not in {"personality", "memories", "wishes"}:
                    bundle.shared[key] = value
        return bundle

    def deliver(self, intent: ExpressionIntent | ActionRequest) -> DeliveryReceipt:
        if self._state not in (LifecycleState.RUNNING, LifecycleState.INITIALIZED):
            return DeliveryReceipt(delivered=False, intent=intent.to_dict(),
                                   error="core is not running")
        if isinstance(intent, ActionRequest):
            allowed, _, reason = self.policy.check(intent)
            if not allowed:
                return DeliveryReceipt(delivered=False, intent=intent.to_dict(),
                                       error=reason)
        payload = intent.to_dict()
        self.delivered.append(payload)
        return DeliveryReceipt(delivered=True, intent=payload)

    def status(self) -> StateSnapshot:
        return self.collector.snapshot(self)
