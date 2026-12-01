"""A carrier-neutral custom environment adapter example."""

from __future__ import annotations

from typing import Any

from oaf import (
    ActionFeedback,
    ActionRequest,
    AdapterStatus,
    AudioPlaybackEvent,
    BaseEnvironmentAdapter,
    CapabilityDescriptor,
    Event,
    ExpressionIntent,
    SpeechIntent,
    VisemeEvent,
)
from oaf.protocols import utcnow


class CustomEnvironmentAdapter(BaseEnvironmentAdapter):
    adapter_id = "custom-environment"
    capabilities = ("text", "expression", "action", "speech",
                    "audio_playback", "viseme", "status", "reconnect")

    def __init__(self, core: Any = None) -> None:
        super().__init__(core)
        self.connection_state = "disconnected"
        self.events: list[dict[str, Any]] = []
        self.feedback: list[dict[str, Any]] = []

    def start(self, core: Any | None = None) -> None:
        super().start(core)
        self.connection_state = "connected"

    def stop(self) -> None:
        self.connection_state = "disconnected"
        super().stop()

    def reconnect(self) -> None:
        self.connection_state = "connecting"
        self.connection_state = "connected"

    def capability_descriptors(self) -> list[CapabilityDescriptor]:
        return [CapabilityDescriptor(name=name) for name in self.capabilities]

    def receive_text(self, text: str, session_id: str = "custom") -> Any:
        return self.receive(Event(event_type="environment.message",
                                  source=self.adapter_id, session_id=session_id,
                                  payload={"text": text}))

    def send(self, intent: Any) -> dict[str, Any]:
        if isinstance(intent, ExpressionIntent):
            self.events.append({"type": "expression", **intent.to_dict()})
            return {"ok": True, "type": "expression"}
        if isinstance(intent, ActionRequest):
            policy = getattr(self.core, "policy", None)
            if policy is not None:
                allowed, _, reason = policy.check(intent)
                if not allowed:
                    feedback = ActionFeedback(request_id=intent.request_id,
                                              status="denied", error=reason)
                    self.feedback.append(feedback.to_dict())
                    return feedback.to_dict()
            feedback = ActionFeedback(request_id=intent.request_id,
                                      status="completed")
            self.feedback.append(feedback.to_dict())
            self.events.append({"type": "action", **intent.to_dict()})
            return feedback.to_dict()
        if isinstance(intent, SpeechIntent):
            self.events.append({"type": "speech", **intent.to_dict()})
            self.events.append({"type": "playback", "state": "completed",
                                "speech_id": intent.speech_id})
            return {"ok": True, "type": "speech"}
        if isinstance(intent, AudioPlaybackEvent):
            self.events.append({"type": "playback", **intent.to_dict()})
            return {"ok": True, "type": "audio_playback"}
        if isinstance(intent, VisemeEvent):
            self.events.append({"type": "viseme", **intent.to_dict()})
            return {"ok": True, "type": "viseme"}
        raise TypeError(f"unsupported intent: {type(intent).__name__}")

    def status(self) -> AdapterStatus:
        return AdapterStatus(
            adapter_id=self.adapter_id,
            lifecycle="started" if self.started else "stopped",
            connection_state=self.connection_state,
            healthy=self.started and self.connection_state == "connected",
            capabilities=list(self.capabilities),
            updated_at=utcnow(),
        )
