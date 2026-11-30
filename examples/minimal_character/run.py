"""最小可运行炼成阵示例。"""

from __future__ import annotations

from pathlib import Path

from oaf import (
    BlankPersonalityModule,
    EchoLLMAdapter,
    InMemoryMemoryModule,
    LocalChatAdapter,
    MockSoulCore,
    SimpleWishModule,
)


def build() -> tuple[MockSoulCore, LocalChatAdapter]:
    root = Path(__file__).resolve().parents[2]
    core = MockSoulCore(name="minimal-alchemy")
    core.register_module(BlankPersonalityModule.from_file(
        root / "templates" / "blank_personality" / "personality.json"))
    memory = InMemoryMemoryModule()
    memory.remember("This is fictional example data.", tags=["example"])
    core.register_module(memory)
    wishes = SimpleWishModule()
    wishes.add("Explore the framework", category="learning",
               priority=0.6, urgency=0.4,
               plan=["read the docs", "replace a module"])
    core.register_module(wishes)
    core.init()
    core.start()
    adapter = LocalChatAdapter(core, EchoLLMAdapter())
    adapter.start(core)
    return core, adapter


def main() -> int:
    core, adapter = build()
    try:
        reply = adapter.send_text("Hello, alchemy framework.", session_id="demo")
        print(reply.text)
        print("state:", core.state)
        print("modules:", [row["module_id"] for row in core.status().modules])
    finally:
        core.shutdown()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
