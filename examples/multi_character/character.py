"""Construct two independent characters in one process."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from oaf import EchoLLMAdapter, LocalChatAdapter, MockSoulCore, MockEnvironmentAdapter

from examples.custom_modules.modules import CustomMemory, CustomPersonality, CustomWishes


class NamedLLM(EchoLLMAdapter):
    def __init__(self, adapter_id: str) -> None:
        self.adapter_id = adapter_id


@dataclass
class Character:
    name: str
    core: MockSoulCore
    personality: CustomPersonality
    memory: CustomMemory
    wishes: CustomWishes
    llm: NamedLLM
    env: MockEnvironmentAdapter
    chat: LocalChatAdapter


def build_character(name: str, memory_fact: str, wish: str,
                    llm_id: str) -> Character:
    core = MockSoulCore(name=name)
    personality = CustomPersonality()
    memory = CustomMemory()
    wishes = CustomWishes()
    memory.remember(memory_fact, tag=name)
    wishes.add(wish)
    core.register_module(personality)
    core.register_module(memory)
    core.register_module(wishes)
    core.start()
    llm = NamedLLM(llm_id)
    env = MockEnvironmentAdapter(core)
    env.start(core)
    chat = LocalChatAdapter(core, llm)
    chat.start(core)
    return Character(name, core, personality, memory, wishes, llm, env, chat)


def build_pair() -> tuple[Character, Character]:
    a = build_character("Aster", "Aster remembers a blue notebook.",
                        "Finish the Aster example.", "llm-a")
    b = build_character("Birch", "Birch remembers a green lamp.",
                        "Finish the Birch example.", "llm-b")
    return a, b


def show() -> None:
    a, b = build_pair()
    try:
        print(a.chat.send_text("hello from A", "a").text)
        print(b.chat.send_text("hello from B", "b").text)
        print("A memory:", a.memory.records)
        print("B memory:", b.memory.records)
        print("A events:", len(a.core.events.seen), "B events:", len(b.core.events.seen))
    finally:
        a.core.shutdown()
        b.core.shutdown()


if __name__ == "__main__":
    show()
