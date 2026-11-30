"""公开生命周期状态。"""

from __future__ import annotations

from enum import Enum


class LifecycleState(str, Enum):
    CREATED = "created"
    INITIALIZED = "initialized"
    STARTING = "starting"
    RUNNING = "running"
    STOPPING = "stopping"
    STOPPED = "stopped"
    FAILED = "failed"
