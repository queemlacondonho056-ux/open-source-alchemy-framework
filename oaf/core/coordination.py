"""模块注册与有序启动/停止。"""

from __future__ import annotations

from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:
    from ..modules.base import Module
    from .soul_core import MockSoulCore


class ModuleRegistry:
    def __init__(self) -> None:
        self._modules: dict[str, "Module"] = {}
        self.errors: list[str] = []

    def register(self, module: "Module") -> None:
        module_id = getattr(module, "module_id", "")
        if not module_id or not isinstance(module_id, str):
            raise ValueError("module_id must be a non-empty string")
        if module_id in self._modules:
            raise ValueError(f"duplicate module_id: {module_id}")
        for method in ("on_start", "on_stop", "on_event", "contribute_context", "status"):
            if not callable(getattr(module, method, None)):
                raise TypeError(f"module {module_id} missing {method}()")
        self._modules[module_id] = module

    def get(self, module_id: str) -> "Module | None":
        return self._modules.get(module_id)

    def all(self) -> tuple["Module", ...]:
        return tuple(self._modules.values())

    def start_all(self, core: "MockSoulCore") -> None:
        for module in self.all():
            try:
                module.on_start(core)
            except Exception as exc:  # noqa: BLE001 - module isolation
                self.errors.append(f"{module.module_id}.on_start: {exc}")

    def stop_all(self, core: "MockSoulCore") -> None:
        for module in reversed(self.all()):
            try:
                module.on_stop(core)
            except Exception as exc:  # noqa: BLE001 - module isolation
                self.errors.append(f"{module.module_id}.on_stop: {exc}")

    def tick_all(self, core: "MockSoulCore") -> list[str]:
        errors: list[str] = []
        for module in self.all():
            try:
                module.tick(core)
            except Exception as exc:  # noqa: BLE001 - module isolation
                errors.append(f"{module.module_id}.tick: {exc}")
        return errors

    def statuses(self) -> list[dict[str, Any]]:
        rows: list[dict[str, Any]] = []
        for module in self.all():
            try:
                detail = module.status()
            except Exception as exc:  # noqa: BLE001
                detail = {"state": "error", "error": str(exc)}
            rows.append({
                "module_id": module.module_id,
                "capabilities": list(getattr(module, "capabilities", ())),
                "detail": detail,
            })
        return rows
