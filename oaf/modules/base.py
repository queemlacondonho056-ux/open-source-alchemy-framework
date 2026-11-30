"""模块基类：只规定协作方式，不规定具体实现。"""

from __future__ import annotations

from typing import TYPE_CHECKING, Any

from ..protocols import Event

if TYPE_CHECKING:
    from ..core.soul_core import MockSoulCore


class Module:
    module_id = "module"
    capabilities: tuple[str, ...] = ()

    def on_start(self, core: "MockSoulCore") -> None:
        """模块被灵魂核心启动。"""

    def on_stop(self, core: "MockSoulCore") -> None:
        """模块被灵魂核心停止。"""

    def accepts_event(self, event: Event) -> bool:
        return True

    def on_event(self, core: "MockSoulCore", event: Event) -> Any:
        """处理事件；可返回 ExpressionIntent / ActionRequest / dict / list。"""
        return None

    def contribute_context(self, core: "MockSoulCore", session_id: str,
                           user_text: str) -> dict[str, Any]:
        """向 build_context 提供结构化背景，不直接拼最终 prompt。"""
        return {}

    def tick(self, core: "MockSoulCore") -> None:
        """周期性维护；没有需要时可留空。"""

    def status(self) -> dict[str, Any]:
        return {"state": "ready"}
