"""最小记忆模块。

它不是完整记忆系统；只用于展示协议和测试替身。
开发者应替换为自己的持久化/检索实现。
"""

from __future__ import annotations

from typing import Any

from ..protocols import MemoryRecord
from .base import Module


class InMemoryMemoryModule(Module):
    module_id = "memory"
    capabilities = ("memory", "recall")

    def __init__(self) -> None:
        self.records: list[MemoryRecord] = []

    def remember(self, text: str, tags: list[str] | None = None,
                 importance: float = 0.5, confidence: float = 0.5,
                 source: str = "developer") -> MemoryRecord:
        record = MemoryRecord(
            text=text.strip(), tags=list(tags or []),
            importance=max(0.0, min(1.0, importance)),
            confidence=max(0.0, min(1.0, confidence)), source=source,
        )
        self.records.append(record)
        return record

    def recall(self, query: str, limit: int = 5) -> list[MemoryRecord]:
        terms = [part for part in query.replace("，", " ").replace("。", " ").split() if part]
        if not terms:
            return self.records[:limit]
        scored = []
        for record in self.records:
            score = sum(1 for term in terms if term in record.text or term in record.tags)
            if score:
                scored.append((score, record))
        scored.sort(key=lambda pair: pair[0], reverse=True)
        return [record for _, record in scored[:limit]]

    def contribute_context(self, core, session_id: str, user_text: str) -> dict[str, Any]:
        return {"memories": [item.to_dict() for item in self.recall(user_text, 5)]}

    def status(self) -> dict[str, Any]:
        return {"state": "ready", "records": len(self.records),
                "mode": "in-memory-test-double"}
