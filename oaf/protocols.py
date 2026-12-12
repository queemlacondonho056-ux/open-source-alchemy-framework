"""公开协议对象。

这些对象只定义交换格式，不规定任何具体角色、模型、记忆或环境。
"""

from __future__ import annotations

from dataclasses import asdict, dataclass, field
from datetime import datetime, timezone
from enum import Enum
from typing import Any
from uuid import uuid4

from .time import is_aware, utcnow


def new_id(prefix: str) -> str:
    return f"{prefix}_{uuid4().hex}"


def _text(value: Any, name: str, *, empty: bool = False) -> None:
    if not isinstance(value, str):
        raise ValueError(f"{name} must be a string")
    if not empty and not value.strip():
        raise ValueError(f"{name} must not be empty")


def _integer(value: Any, name: str, minimum: int = 0) -> None:
    # bool is an int subclass; reject it explicitly.
    if type(value) is not int or value < minimum:
        raise ValueError(f"{name} must be an integer >= {minimum}")


def _number(value: Any, name: str, minimum: float = 0.0,
            maximum: float = 1.0) -> None:
    if type(value) not in (int, float) or not (minimum <= float(value) <= maximum):
        raise ValueError(f"{name} must be a number in [{minimum}, {maximum}]")


@dataclass(slots=True)
class Event:
    event_type: str
    payload: dict[str, Any] = field(default_factory=dict)
    source: str = "unknown"
    target: str = "soul"
    session_id: str = "default"
    event_id: str = field(default_factory=lambda: new_id("evt"))
    timestamp: str = field(default_factory=utcnow)
    status: str = "pending"
    error: str = ""
    protocol_version: str = "0.1"
    metadata: dict[str, Any] = field(default_factory=dict)

    def __post_init__(self) -> None:
        _text(self.event_id, "event_id")
        _text(self.source, "source")
        _text(self.target, "target")
        _text(self.session_id, "session_id")
        _text(self.event_type, "event_type")
        if self.status not in {"pending", "processing", "processed", "failed", "duplicate"}:
            raise ValueError(f"invalid event status: {self.status}")
        if not isinstance(self.payload, dict) or not isinstance(self.metadata, dict):
            raise ValueError("payload and metadata must be objects")
        if not is_aware(self.timestamp):
            raise ValueError("timestamp must be RFC 3339 with an explicit offset")

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(slots=True)
class EventResult:
    event_id: str
    status: str
    outputs: list[dict[str, Any]] = field(default_factory=list)
    error: str = ""
    duplicate: bool = False

    def __post_init__(self) -> None:
        _text(self.event_id, "event_id")
        if self.status not in {"processed", "duplicate", "failed"}:
            raise ValueError(f"invalid EventResult status: {self.status}")
        if not isinstance(self.outputs, list) or not isinstance(self.error, str):
            raise ValueError("outputs must be a list and error must be a string")

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(slots=True)
class StateSnapshot:
    state: str
    version: int
    timestamp: str
    modules: list[dict[str, Any]] = field(default_factory=list)
    errors: list[str] = field(default_factory=list)
    metadata: dict[str, Any] = field(default_factory=dict)

    def __post_init__(self) -> None:
        if self.state not in {"created", "initialized", "starting", "running",
                              "stopping", "stopped", "failed"}:
            raise ValueError(f"invalid state: {self.state}")
        _integer(self.version, "version", 1)
        _text(self.timestamp, "timestamp")
        if not is_aware(self.timestamp):
            raise ValueError("timestamp must be RFC 3339 with an explicit offset")
        if not isinstance(self.modules, list) or not isinstance(self.errors, list):
            raise ValueError("modules and errors must be lists")
        if not isinstance(self.metadata, dict):
            raise ValueError("metadata must be an object")

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(slots=True)
class MemoryRecord:
    text: str
    memory_id: str = field(default_factory=lambda: new_id("mem"))
    tags: list[str] = field(default_factory=list)
    importance: float = 0.5
    confidence: float = 0.5
    source: str = "unknown"
    status: str = "active"
    created_at: str = field(default_factory=utcnow)
    metadata: dict[str, Any] = field(default_factory=dict)
    last_used_at: str = ""
    use_count: int = 0
    superseded_by: str = ""

    def __post_init__(self) -> None:
        _text(self.memory_id, "memory_id")
        _text(self.text, "text")
        _number(self.importance, "importance")
        _number(self.confidence, "confidence")
        if self.status not in {"active", "superseded", "archived"}:
            raise ValueError(f"invalid memory status: {self.status}")
        if not isinstance(self.tags, list) or not isinstance(self.metadata, dict):
            raise ValueError("tags must be a list and metadata must be an object")
        if not isinstance(self.last_used_at, str) or not isinstance(self.superseded_by, str):
            raise ValueError("last_used_at and superseded_by must be strings")
        if type(self.use_count) is not int or self.use_count < 0:
            raise ValueError("use_count must be an integer >= 0")

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(slots=True)
class WishRecord:
    title: str
    wish_id: str = field(default_factory=lambda: new_id("wish"))
    category: str = "general"
    priority: float = 0.5
    urgency: float = 0.5
    progress: float = 0.0
    status: str = "active"
    source: str = "developer"
    plan: list[str] = field(default_factory=list)
    metadata: dict[str, Any] = field(default_factory=dict)
    confidence: float = 0.5
    activation_score: float = 0.0
    activated_at: str = ""
    cooldown_until: str = ""

    def __post_init__(self) -> None:
        _text(self.wish_id, "wish_id")
        _text(self.title, "title")
        _number(self.priority, "priority")
        _number(self.urgency, "urgency")
        _number(self.progress, "progress")
        _number(self.confidence, "confidence")
        _number(self.activation_score, "activation_score")
        if self.status not in {"active", "done", "paused", "archived"}:
            raise ValueError(f"invalid wish status: {self.status}")
        if not isinstance(self.plan, list) or not isinstance(self.metadata, dict):
            raise ValueError("plan must be a list and metadata must be an object")
        if not isinstance(self.activated_at, str) or not isinstance(self.cooldown_until, str):
            raise ValueError("activated_at and cooldown_until must be strings")

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(slots=True)
class ExpressionIntent:
    text: str = ""
    emotion: str = "neutral"
    actions: list[str] = field(default_factory=list)
    voice: str = ""
    session_id: str = "default"
    metadata: dict[str, Any] = field(default_factory=dict)

    def __post_init__(self) -> None:
        if not isinstance(self.text, str) or not isinstance(self.emotion, str):
            raise ValueError("text and emotion must be strings")
        if not isinstance(self.actions, list) or not isinstance(self.metadata, dict):
            raise ValueError("actions must be a list and metadata must be an object")

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(slots=True)
class ActionRequest:
    action_type: str
    target: str = ""
    payload: dict[str, Any] = field(default_factory=dict)
    safety_level: str = "normal"
    approved: bool = False
    request_id: str = field(default_factory=lambda: new_id("act"))
    metadata: dict[str, Any] = field(default_factory=dict)

    def __post_init__(self) -> None:
        _text(self.request_id, "request_id")
        _text(self.action_type, "action_type")
        if self.safety_level not in {"normal", "sensitive", "physical"}:
            raise ValueError(f"invalid safety_level: {self.safety_level}")
        if type(self.approved) is not bool:
            raise ValueError("approved must be a boolean")
        if not isinstance(self.payload, dict) or not isinstance(self.metadata, dict):
            raise ValueError("payload and metadata must be objects")

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(slots=True)
class SafetyPolicy:
    """最小安全策略：只描述允许、拒绝和需要审批的动作。"""

    allowed_actions: list[str] = field(default_factory=list)
    denied_actions: list[str] = field(default_factory=list)
    require_approval: list[str] = field(default_factory=list)
    default_allow: bool = False

    def __post_init__(self) -> None:
        for name in ("allowed_actions", "denied_actions", "require_approval"):
            if not isinstance(getattr(self, name), list):
                raise ValueError(f"{name} must be a list")
        if type(self.default_allow) is not bool:
            raise ValueError("default_allow must be a boolean")

    def check(self, action: ActionRequest) -> tuple[bool, bool, str]:
        name = action.action_type
        if name in self.denied_actions:
            return False, False, "动作在拒绝列表中"
        if name in self.require_approval:
            return bool(action.approved), True, "动作需要人工审批"
        if name in self.allowed_actions or self.default_allow:
            return True, False, "允许"
        return False, False, "动作不在允许列表中"

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(slots=True)
class ContextBundle:
    session_id: str
    user_text: str
    personality: dict[str, Any] = field(default_factory=dict)
    memories: list[dict[str, Any]] = field(default_factory=list)
    wishes: list[dict[str, Any]] = field(default_factory=list)
    shared: dict[str, Any] = field(default_factory=dict)
    history: list[dict[str, Any]] = field(default_factory=list)
    summary: str = ""
    channel_context: list[dict[str, Any]] = field(default_factory=list)
    token_budget: int = 0

    def system_prompt(self) -> str:
        name = self.personality.get("name") or "Unnamed Character"
        identity = self.personality.get("identity") or "A virtual character."
        voice = self.personality.get("voice") or "Speak naturally."
        boundaries = self.personality.get("boundaries") or []
        lines = [f"# Character: {name}", identity, f"Voice: {voice}"]
        if boundaries:
            lines.append("Boundaries:")
            lines.extend(f"- {item}" for item in boundaries)
        if self.summary:
            lines.append("Earlier conversation summary:")
            lines.append(self.summary)
        if self.channel_context:
            lines.append("Recent cross-session context:")
            lines.extend(f"- {item.get('text', '')}" for item in self.channel_context)
        if self.memories:
            lines.append("Relevant memory:")
            lines.extend(f"- {item.get('text', '')}" for item in self.memories)
        if self.wishes:
            lines.append("Active wishes:")
            lines.extend(f"- {item.get('title', '')}" for item in self.wishes)
        return "\n".join(lines)


@dataclass(slots=True)
class DeliveryReceipt:
    delivered: bool
    intent: dict[str, Any] = field(default_factory=dict)
    error: str = ""
    receipt_id: str = field(default_factory=lambda: new_id("rcpt"))

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


class ConnectionState(str, Enum):
    DISCONNECTED = "disconnected"
    CONNECTING = "connecting"
    CONNECTED = "connected"
    DEGRADED = "degraded"
    ERROR = "error"


@dataclass(slots=True)
class AdapterStatus:
    """Typed carrier status; Mapping-style access keeps old callers working."""

    adapter_id: str
    lifecycle: str
    connection_state: str
    healthy: bool
    capabilities: list[str] = field(default_factory=list)
    updated_at: str = field(default_factory=utcnow)
    last_error: str = ""
    metadata: dict[str, Any] = field(default_factory=dict)

    def __post_init__(self) -> None:
        _text(self.adapter_id, "adapter_id")
        if self.lifecycle not in {"created", "started", "stopped", "error"}:
            raise ValueError(f"invalid adapter lifecycle: {self.lifecycle}")
        if self.connection_state not in {state.value for state in ConnectionState}:
            raise ValueError(f"invalid connection_state: {self.connection_state}")
        if type(self.healthy) is not bool:
            raise ValueError("healthy must be a boolean")
        if not isinstance(self.capabilities, list) or not isinstance(self.metadata, dict):
            raise ValueError("capabilities must be a list and metadata must be an object")
        if not isinstance(self.last_error, str):
            raise ValueError("last_error must be a string")

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)

    def __getitem__(self, key: str) -> Any:
        return self.to_dict()[key]

    def get(self, key: str, default: Any = None) -> Any:
        return self.to_dict().get(key, default)


@dataclass(slots=True)
class CapabilityDescriptor:
    """A carrier declares what it actually supports; no implied capability."""

    name: str
    supported: bool = True
    version: str = "0.1"
    description: str = ""
    metadata: dict[str, Any] = field(default_factory=dict)

    def __post_init__(self) -> None:
        _text(self.name, "name")
        if type(self.supported) is not bool:
            raise ValueError("supported must be a boolean")
        if not isinstance(self.version, str) or not isinstance(self.description, str):
            raise ValueError("version and description must be strings")
        if not isinstance(self.metadata, dict):
            raise ValueError("metadata must be an object")

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(slots=True)
class SpeechIntent:
    """A request to synthesize/play speech; it carries no audio payload."""

    text: str
    language: str = "zh-CN"
    voice_id: str = ""
    speech_id: str = field(default_factory=lambda: new_id("speech"))
    session_id: str = "default"
    metadata: dict[str, Any] = field(default_factory=dict)

    def __post_init__(self) -> None:
        _text(self.text, "text")
        _text(self.speech_id, "speech_id")
        if not isinstance(self.language, str) or len(self.language) < 2:
            raise ValueError("language must be a string of at least 2 characters")
        if not isinstance(self.voice_id, str) or not isinstance(self.session_id, str):
            raise ValueError("voice_id and session_id must be strings")
        if not isinstance(self.metadata, dict):
            raise ValueError("metadata must be an object")

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(slots=True)
class AudioPlaybackEvent:
    """State transition for an audio playback task."""

    state: str
    playback_id: str = field(default_factory=lambda: new_id("play"))
    speech_id: str = ""
    session_id: str = "default"
    timestamp_ms: int = field(default_factory=lambda: int(datetime.now(timezone.utc).timestamp() * 1000))
    error: str = ""
    metadata: dict[str, Any] = field(default_factory=dict)

    def __post_init__(self) -> None:
        if self.state not in {"queued", "started", "paused", "resumed",
                              "completed", "stopped", "failed"}:
            raise ValueError(f"invalid playback state: {self.state}")
        _text(self.playback_id, "playback_id")
        _integer(self.timestamp_ms, "timestamp_ms", 0)
        if not isinstance(self.speech_id, str) or not isinstance(self.session_id, str):
            raise ValueError("speech_id and session_id must be strings")
        if not isinstance(self.error, str) or not isinstance(self.metadata, dict):
            raise ValueError("error must be a string and metadata must be an object")

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(slots=True)
class VisemeEvent:
    """A carrier-neutral lip-sync cue. Time is in milliseconds."""

    viseme_id: str
    start_ms: int
    duration_ms: int
    sequence: int = 0
    speech_id: str = ""
    session_id: str = "default"
    metadata: dict[str, Any] = field(default_factory=dict)

    def __post_init__(self) -> None:
        _text(self.viseme_id, "viseme_id")
        _integer(self.start_ms, "start_ms", 0)
        _integer(self.duration_ms, "duration_ms", 1)
        _integer(self.sequence, "sequence", 0)
        if not isinstance(self.speech_id, str) or not isinstance(self.session_id, str):
            raise ValueError("speech_id and session_id must be strings")
        if not isinstance(self.metadata, dict):
            raise ValueError("metadata must be an object")

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(slots=True)
class ActionFeedback:
    """Execution feedback for an ActionRequest."""

    request_id: str
    status: str = "accepted"
    result: dict[str, Any] = field(default_factory=dict)
    error: str = ""
    session_id: str = "default"
    timestamp_ms: int = field(default_factory=lambda: int(datetime.now(timezone.utc).timestamp() * 1000))

    def __post_init__(self) -> None:
        _text(self.request_id, "request_id")
        if self.status not in {"accepted", "running", "completed",
                               "denied", "failed", "cancelled"}:
            raise ValueError(f"invalid action feedback status: {self.status}")
        _integer(self.timestamp_ms, "timestamp_ms", 0)
        if not isinstance(self.result, dict) or not isinstance(self.error, str):
            raise ValueError("result must be an object and error must be a string")

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)
