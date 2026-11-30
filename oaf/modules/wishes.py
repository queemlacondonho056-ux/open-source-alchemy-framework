"""最小愿望模块。

只展示“愿望可以被列出、竞争、反馈进度”的接口；
不包含自动愿望生成器或私有目标体系。
"""

from __future__ import annotations

from typing import Any

from ..protocols import WishRecord
from .base import Module


class SimpleWishModule(Module):
    module_id = "wishes"
    capabilities = ("wishes", "priority")

    def __init__(self, wishes: list[WishRecord] | None = None) -> None:
        self.wishes = list(wishes or [])

    def add(self, title: str, *, category: str = "general",
            priority: float = 0.5, urgency: float = 0.5,
            plan: list[str] | None = None) -> WishRecord:
        wish = WishRecord(title=title, category=category,
                          priority=max(0.0, min(1.0, priority)),
                          urgency=max(0.0, min(1.0, urgency)),
                          plan=list(plan or []))
        self.wishes.append(wish)
        return wish

    def active(self) -> list[WishRecord]:
        return [wish for wish in self.wishes if wish.status == "active"]

    def ranked(self, limit: int = 3) -> list[WishRecord]:
        return sorted(self.active(), key=lambda w: (w.urgency + w.priority),
                      reverse=True)[:limit]

    def feedback(self, wish_id: str, progress: float) -> bool:
        for wish in self.wishes:
            if wish.wish_id == wish_id:
                wish.progress = max(0.0, min(1.0, progress))
                if wish.progress >= 1.0:
                    wish.status = "done"
                return True
        return False

    def contribute_context(self, core, session_id: str, user_text: str) -> dict[str, Any]:
        return {"wishes": [item.to_dict() for item in self.ranked(3)]}

    def status(self) -> dict[str, Any]:
        return {"state": "ready", "active": len(self.active())}
