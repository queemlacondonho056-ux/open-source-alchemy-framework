"""空白人格模块。

这里没有预置角色的人格、语气、关系或经历。
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from .base import Module

REQUIRED = ("name", "identity", "voice")


class BlankPersonalityModule(Module):
    module_id = "personality"
    capabilities = ("personality", "system_prompt")

    def __init__(self, data: dict[str, Any]):
        missing = [key for key in REQUIRED if not str(data.get(key, "")).strip()]
        if missing:
            raise ValueError(f"personality missing: {', '.join(missing)}")
        self.data = {
            "name": str(data["name"]).strip(),
            "identity": str(data["identity"]).strip(),
            "voice": str(data["voice"]).strip(),
            "values": list(data.get("values") or []),
            "boundaries": list(data.get("boundaries") or []),
            "style_examples": list(data.get("style_examples") or []),
            "metadata": dict(data.get("metadata") or {}),
        }

    @classmethod
    def from_file(cls, path: str | Path) -> "BlankPersonalityModule":
        data = json.loads(Path(path).read_text(encoding="utf-8"))
        if not isinstance(data, dict):
            raise ValueError("personality root must be an object")
        return cls(data)

    def contribute_context(self, core, session_id: str, user_text: str) -> dict[str, Any]:
        return {"personality": dict(self.data)}

    def status(self) -> dict[str, Any]:
        return {"state": "ready", "name": self.data["name"]}
