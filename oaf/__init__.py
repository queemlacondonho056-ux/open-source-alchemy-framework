"""Open Source Alchemy Framework — 虚拟角色通用炼成阵。

本包只包含公开架构、协议和 Mock 实现，不包含任何私有角色数据。
"""

from .protocols import (
    ActionFeedback,
    ActionRequest,
    AdapterStatus,
    AudioPlaybackEvent,
    CapabilityDescriptor,
    ConnectionState,
    ContextBundle,
    Event,
    EventResult,
    ExpressionIntent,
    MemoryRecord,
    SafetyPolicy,
    SpeechIntent,
    StateSnapshot,
    VisemeEvent,
    WishRecord,
)
from .core.soul_core import MockSoulCore, SoulCore
from .modules.personality import BlankPersonalityModule
from .modules.memory import InMemoryMemoryModule
from .modules.wishes import SimpleWishModule
from .modules.llm import BaseLLMAdapter, EchoLLMAdapter
from .modules.base import Module
from .adapters.base import BaseEnvironmentAdapter
from .adapters.desktop_pet import DesktopPetAdapter, MockDesktopPetAdapter
from .adapters.local_chat import LocalChatAdapter
from .adapters.mock_environment import MockEnvironmentAdapter
from .context import ContextAssembler, ContextPolicy
from .continuity import ContinuityAnchor, canonical_fingerprint
from .migrations import STATE_SCHEMA_VERSION, migrate_document
from .policies import (
    AutonomyPolicy,
    OutboundPolicy,
    ProactiveDecision,
    ProactivePolicy,
    WishCandidate,
)
from .persistence import JsonlEventStore, JsonMemoryStore, JsonSessionStore
from .ports import EventStore, MemoryStore, SessionStore

__all__ = [
    "ActionFeedback", "ActionRequest", "AdapterStatus", "AudioPlaybackEvent",
    "CapabilityDescriptor", "ConnectionState", "ContextBundle", "Event",
    "EventResult", "ExpressionIntent", "MemoryRecord", "SafetyPolicy",
    "SpeechIntent", "StateSnapshot", "VisemeEvent", "WishRecord",
    "SoulCore", "MockSoulCore",
    "BlankPersonalityModule", "InMemoryMemoryModule", "SimpleWishModule",
    "BaseLLMAdapter", "EchoLLMAdapter", "Module",
    "BaseEnvironmentAdapter", "DesktopPetAdapter", "MockDesktopPetAdapter",
    "LocalChatAdapter", "MockEnvironmentAdapter",
    "ContextAssembler", "ContextPolicy",
    "ContinuityAnchor", "canonical_fingerprint",
    "STATE_SCHEMA_VERSION", "migrate_document",
    "AutonomyPolicy", "OutboundPolicy", "ProactiveDecision", "ProactivePolicy",
    "WishCandidate",
    "JsonlEventStore", "JsonMemoryStore", "JsonSessionStore",
    "EventStore", "MemoryStore", "SessionStore",
]

__version__ = "1.1.0"
PROTOCOL_VERSION = "0.1"
