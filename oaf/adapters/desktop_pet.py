"""载体无关的桌面桌宠接口。

这里只定义接入协议，不包含 Live2D/Godot 资产或具体动画实现。
"""

from __future__ import annotations

import time
from typing import Any

from ..protocols import (
    ActionFeedback,
    ActionRequest,
    AdapterStatus,
    AudioPlaybackEvent,
    CapabilityDescriptor,
    ConnectionState,
    Event,
    EventResult,
    ExpressionIntent,
    SpeechIntent,
    VisemeEvent,
    new_id,
    utcnow,
)
from .base import BaseEnvironmentAdapter
from .state import AudioPlaybackTracker, ProtocolStateError, VisemeSequenceTracker

SUPPORTED_CAPABILITIES = (
    "text", "expression", "action", "speech",
    "audio_playback", "viseme", "status", "reconnect",
)


class DesktopPetAdapter(BaseEnvironmentAdapter):
    """桌宠接入的公共层；具体载体继承它并映射自己的动画/TTS。"""

    adapter_id = "desktop-pet"
    capabilities = SUPPORTED_CAPABILITIES

    def __init__(self, core: Any = None) -> None:
        super().__init__(core)
        self.connection_state = ConnectionState.DISCONNECTED
        self.last_error = ""
        self.unsupported_capabilities: tuple[str, ...] = ()
        self.playback_tracker = AudioPlaybackTracker()
        self.viseme_tracker = VisemeSequenceTracker()

    def initialize(self, core: Any | None = None) -> None:
        """Alias for the carrier lifecycle; starts the adapter and connects."""
        self.start(core)

    def start(self, core: Any | None = None) -> None:
        super().start(core)
        self.connect()

    def stop(self) -> None:
        self.disconnect()
        super().stop()

    def connect(self) -> None:
        self.connection_state = ConnectionState.CONNECTED
        self.last_error = ""

    def disconnect(self) -> None:
        self.connection_state = ConnectionState.DISCONNECTED

    def reconnect(self) -> None:
        self.connection_state = ConnectionState.CONNECTING
        self.connect()

    def supports(self, capability: str) -> bool:
        return capability in self.capabilities and capability not in self.unsupported_capabilities

    def capability_descriptors(self) -> list[CapabilityDescriptor]:
        return [CapabilityDescriptor(
            name=name,
            supported=name not in self.unsupported_capabilities,
            description=f"desktop pet capability: {name}",
        ) for name in self.capabilities]

    def _reject(self, capability: str, request: Any) -> dict[str, Any]:
        payload = {"ok": False, "allowed": False,
                   "error": f"unsupported capability: {capability}",
                   "capability": capability}
        for key in ("request_id", "speech_id", "playback_id", "viseme_id"):
            value = getattr(request, key, "")
            if value:
                payload[key] = value
        self.last_error = payload["error"]
        return payload

    def receive_text(self, text: str, session_id: str = "desktop") -> Any:
        """Translate user text into the same Event protocol as other adapters."""
        event = Event(
            event_type="environment.message",
            source=self.adapter_id,
            target="soul",
            session_id=session_id,
            payload={"text": text},
        )
        if not self.supports("text"):
            return EventResult(event_id=event.event_id, status="failed",
                               error="unsupported capability: text")
        return self.receive(event)

    def send_text(self, text: str, session_id: str = "desktop") -> dict[str, Any]:
        return self.send(ExpressionIntent(text=text, session_id=session_id,
                                          metadata={"adapter": self.adapter_id}))

    def send(self, intent: ExpressionIntent | ActionRequest | SpeechIntent |
             AudioPlaybackEvent | VisemeEvent) -> dict[str, Any]:
        mapping = {
            ExpressionIntent: "expression",
            ActionRequest: "action",
            SpeechIntent: "speech",
            AudioPlaybackEvent: "audio_playback",
            VisemeEvent: "viseme",
        }
        capability = mapping.get(type(intent))
        if capability is None:
            raise TypeError(f"unsupported desktop intent: {type(intent).__name__}")
        if not self.supports(capability):
            return self._reject(capability, intent)
        if isinstance(intent, ExpressionIntent):
            return self.on_expression(intent)
        if isinstance(intent, ActionRequest):
            return self.on_action(intent)
        if isinstance(intent, SpeechIntent):
            return self.on_speech(intent)
        if isinstance(intent, AudioPlaybackEvent):
            return self.on_playback(intent)
        if isinstance(intent, VisemeEvent):
            return self.on_viseme(intent)
        raise TypeError(f"unsupported desktop intent: {type(intent).__name__}")

    def on_expression(self, intent: ExpressionIntent) -> dict[str, Any]:
        return {"ok": True, "type": "expression", "intent": intent.to_dict()}

    def on_action(self, request: ActionRequest) -> dict[str, Any]:
        policy = getattr(self.core, "policy", None)
        if policy is not None:
            allowed, _, reason = policy.check(request)
            if not allowed:
                return ActionFeedback(request_id=request.request_id,
                                      status="denied", error=reason,
                                      session_id=request.metadata.get("session_id", "desktop")).to_dict()
        return ActionFeedback(request_id=request.request_id,
                              status="accepted").to_dict()

    def on_speech(self, intent: SpeechIntent) -> dict[str, Any]:
        return {"ok": True, "type": "speech", "intent": intent.to_dict()}

    def on_playback(self, event: AudioPlaybackEvent) -> dict[str, Any]:
        try:
            result = self.playback_tracker.apply(event)
        except ProtocolStateError as exc:
            self.last_error = str(exc)
            return {"ok": False, "type": "audio_playback",
                    "error": str(exc), "playback_id": event.playback_id}
        return {"ok": True, "type": "audio_playback",
                "event": event.to_dict(), **result}

    def on_viseme(self, event: VisemeEvent) -> dict[str, Any]:
        try:
            result = self.viseme_tracker.apply(event)
        except ProtocolStateError as exc:
            self.last_error = str(exc)
            return {"ok": False, "type": "viseme",
                    "error": str(exc), "viseme_id": event.viseme_id}
        return {"ok": True, "type": "viseme",
                "event": event.to_dict(), **result}

    def status(self) -> AdapterStatus:
        return AdapterStatus(
            adapter_id=self.adapter_id,
            lifecycle="started" if self.started else "stopped",
            connection_state=self.connection_state.value,
            healthy=self.started and self.connection_state is ConnectionState.CONNECTED,
            capabilities=list(self.capabilities),
            updated_at=utcnow(),
            last_error=self.last_error,
            metadata={"unsupported_capabilities": list(self.unsupported_capabilities)},
        )

    def health(self) -> dict[str, Any]:
        payload = super().health()
        payload.update({"connection_state": self.connection_state.value,
                        "last_error": self.last_error})
        return payload


class MockDesktopPetAdapter(DesktopPetAdapter):
    """只证明协议可用；不加载模型、不播放音频、不连接 TTS。"""

    adapter_id = "mock-desktop-pet"

    def __init__(self, core: Any = None) -> None:
        super().__init__(core)
        self.outbound: list[dict[str, Any]] = []
        self.playback_events: list[dict[str, Any]] = []
        self.viseme_events: list[dict[str, Any]] = []
        self.action_feedback: list[dict[str, Any]] = []
        self.received_text: list[str] = []

    def receive_text(self, text: str, session_id: str = "desktop") -> Any:
        self.received_text.append(text)
        return super().receive_text(text, session_id)

    def on_expression(self, intent: ExpressionIntent) -> dict[str, Any]:
        payload = intent.to_dict()
        self.outbound.append(payload)
        return {"ok": True, "type": "expression", "intent": payload}

    def on_action(self, request: ActionRequest) -> dict[str, Any]:
        result = super().on_action(request)
        if result.get("status") != "denied":
            result = ActionFeedback(request_id=request.request_id,
                                    status="completed",
                                    result={"simulated": True}).to_dict()
        self.action_feedback.append(result)
        return result

    def on_speech(self, intent: SpeechIntent) -> dict[str, Any]:
        self.outbound.append({"type": "speech", **intent.to_dict()})
        playback_id = new_id("play")
        base_ms = int(time.time() * 1000)
        for index, state in enumerate(("queued", "started", "completed")):
            result = self.on_playback(AudioPlaybackEvent(
                state=state, playback_id=playback_id, speech_id=intent.speech_id,
                session_id=intent.session_id, timestamp_ms=base_ms + index))
            if not result.get("ok"):
                return result
        for index, start in enumerate((0, 150, 300)):
            result = self.on_viseme(VisemeEvent(
                viseme_id=f"viseme-{index + 1}", start_ms=start,
                duration_ms=120, sequence=index, speech_id=intent.speech_id,
                session_id=intent.session_id))
            if not result.get("ok"):
                return result
        return {"ok": True, "type": "speech", "intent": intent.to_dict(),
                "simulated_playback": True, "playback_id": playback_id}

    def on_playback(self, event: AudioPlaybackEvent) -> dict[str, Any]:
        result = super().on_playback(event)
        if result.get("ok") and not result.get("duplicate"):
            self.playback_events.append(event.to_dict())
        return result

    def on_viseme(self, event: VisemeEvent) -> dict[str, Any]:
        result = super().on_viseme(event)
        if result.get("ok") and not result.get("duplicate"):
            self.viseme_events.append(event.to_dict())
        return result
