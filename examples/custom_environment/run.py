"""Run a custom environment adapter against the public core."""

from __future__ import annotations

from oaf import (ActionRequest, BlankPersonalityModule, ExpressionIntent,
                 MockSoulCore, SpeechIntent, VisemeEvent)

from .adapter import CustomEnvironmentAdapter


def main() -> int:
    core = MockSoulCore(name="custom-environment-example")
    core.register_module(BlankPersonalityModule({
        "name": "Nova", "identity": "A neutral example.", "voice": "Concise."}))
    core.start()
    env = CustomEnvironmentAdapter(core)
    env.start(core)
    env.send(ExpressionIntent(text="hello"))
    env.send(ActionRequest(action_type="expression", target="carrier", approved=True))
    env.send(SpeechIntent(text="hello", voice_id="demo"))
    env.send(VisemeEvent(viseme_id="v1", start_ms=0, duration_ms=100))
    print("events:", len(env.events))
    print("feedback:", env.feedback)
    print("status:", env.status().connection_state)
    env.stop()
    core.shutdown()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
