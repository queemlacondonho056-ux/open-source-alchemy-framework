"""Build a core from the external custom modules without editing oaf/."""

from __future__ import annotations

from oaf import EchoLLMAdapter, LocalChatAdapter, MockSoulCore

from .modules import CustomMemory, CustomPersonality, CustomWishes


def build():
    core = MockSoulCore(name="custom-modules-example")
    personality = CustomPersonality()
    memory = CustomMemory()
    wishes = CustomWishes()
    memory.remember("A fictional example fact.", tag="custom")
    wishes.add("Explore a custom module")
    core.register_module(personality)
    core.register_module(memory)
    core.register_module(wishes)
    core.start()
    adapter = LocalChatAdapter(core, EchoLLMAdapter())
    adapter.start(core)
    return core, adapter, personality, memory, wishes


def main() -> int:
    core, adapter, personality, memory, wishes = build()
    try:
        reply = adapter.send_text("Hello from a custom module set.", "custom")
        print(reply.text)
        print("personality:", personality.data["name"])
        print("memories:", len(memory.records))
        print("wishes:", len(wishes.items))
    finally:
        core.shutdown()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
