"""状态快照收集。"""

from __future__ import annotations

from typing import TYPE_CHECKING, Any

from ..protocols import StateSnapshot, utcnow

if TYPE_CHECKING:
    from .soul_core import MockSoulCore


class StatusCollector:
    def __init__(self) -> None:
        self.version = 0

    def snapshot(self, core: "MockSoulCore") -> StateSnapshot:
        self.version += 1
        return StateSnapshot(
            state=core.state,
            version=self.version,
            timestamp=utcnow(),
            modules=core.registry.statuses(),
            errors=list(core.errors),
            metadata={"name": core.name, "protocol_version": "0.1"},
        )

    def summary(self, core: "MockSoulCore") -> dict[str, Any]:
        return self.snapshot(core).to_dict()
