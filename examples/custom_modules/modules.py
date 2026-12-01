"""Neutral examples of replacing all three public module roles."""

from __future__ import annotations

from typing import Any

from oaf import Module


class CustomPersonality(Module):
    module_id = "custom-personality"
    capabilities = ("personality",)

    def __init__(self) -> None:
        self.data = {
            "name": "Aster",
            "identity": "A fictional guide created for this example.",
            "voice": "Clear, calm, and concise.",
            "values": ["clarity", "consent"],
            "boundaries": ["Do not claim to be human."],
        }

    def contribute_context(self, core, session_id: str, user_text: str) -> dict[str, Any]:
        return {"personality": dict(self.data)}

    def status(self) -> dict[str, Any]:
        return {"state": "ready", "kind": "custom-personality"}


class CustomMemory(Module):
    module_id = "custom-memory"
    capabilities = ("memory", "recall")

    def __init__(self) -> None:
        self.records: list[dict[str, Any]] = []

    def remember(self, text: str, tag: str = "example") -> dict[str, Any]:
        record = {"text": text, "tag": tag}
        self.records.append(record)
        return record

    def recall(self, query: str = "") -> list[dict[str, Any]]:
        if not query:
            return list(self.records)
        return [row for row in self.records
                if query in row["text"] or query in row["tag"]]

    def contribute_context(self, core, session_id: str, user_text: str) -> dict[str, Any]:
        return {"memories": self.recall()}

    def status(self) -> dict[str, Any]:
        return {"state": "ready", "records": len(self.records)}


class CustomWishes(Module):
    module_id = "custom-wishes"
    capabilities = ("wishes",)

    def __init__(self) -> None:
        self.items: list[dict[str, Any]] = []

    def add(self, title: str) -> dict[str, Any]:
        item = {"title": title, "progress": 0.0, "status": "active"}
        self.items.append(item)
        return item

    def feedback(self, title: str, progress: float) -> bool:
        for item in self.items:
            if item["title"] == title:
                item["progress"] = max(0.0, min(1.0, progress))
                return True
        return False

    def active(self) -> list[dict[str, Any]]:
        return [item for item in self.items if item["status"] == "active"]

    def contribute_context(self, core, session_id: str, user_text: str) -> dict[str, Any]:
        return {"wishes": self.active()}

    def status(self) -> dict[str, Any]:
        return {"state": "ready", "active": len(self.active())}
