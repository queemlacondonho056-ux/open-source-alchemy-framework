"""Independent tests for the public framework."""

from __future__ import annotations

import json
import subprocess
import sys
import unittest
from pathlib import Path

from oaf import (
    ActionRequest,
    BlankPersonalityModule,
    EchoLLMAdapter,
    Event,
    ExpressionIntent,
    InMemoryMemoryModule,
    LocalChatAdapter,
    MockEnvironmentAdapter,
    MockSoulCore,
    SimpleWishModule,
)
from oaf.modules.base import Module

ROOT = Path(__file__).resolve().parents[1]
TEMPLATE = ROOT / "templates" / "blank_personality" / "personality.json"


def personality() -> BlankPersonalityModule:
    return BlankPersonalityModule.from_file(TEMPLATE)


def make_core() -> MockSoulCore:
    core = MockSoulCore()
    core.register_module(personality())
    core.register_module(InMemoryMemoryModule())
    core.register_module(SimpleWishModule())
    return core


class LifecycleTests(unittest.TestCase):
    def test_init_start_stop(self):
        core = MockSoulCore()
        self.assertEqual(core.state, "created")
        core.init()
        self.assertEqual(core.state, "initialized")
        core.start()
        self.assertEqual(core.state, "running")
        core.shutdown()
        self.assertEqual(core.state, "stopped")

    def test_cannot_register_after_start(self):
        core = make_core()
        core.start()
        with self.assertRaises(RuntimeError):
            core.register_module(InMemoryMemoryModule())
        core.shutdown()

    def test_duplicate_module(self):
        core = MockSoulCore()
        core.register_module(InMemoryMemoryModule())
        with self.assertRaises(ValueError):
            core.register_module(InMemoryMemoryModule())

    def test_module_start_failure_is_isolated(self):
        class Bad(Module):
            module_id = "bad"
            def on_start(self, core):
                raise RuntimeError("boom")
        core = MockSoulCore()
        core.register_module(Bad())
        core.start()
        self.assertEqual(core.state, "running")
        self.assertTrue(any("bad.on_start" in item for item in core.errors))
        core.shutdown()


class EventTests(unittest.TestCase):
    def test_external_event_and_duplicate(self):
        core = make_core()
        core.start()
        event = Event(event_type="environment.message", payload={"text": "hi"},
                      source="test")
        first = core.receive_event(event)
        second = core.receive_event(event)
        self.assertEqual(first.status, "processed")
        self.assertEqual(second.status, "duplicate")
        self.assertTrue(second.duplicate)
        core.shutdown()

    def test_module_exception_isolated(self):
        class BadEvent(Module):
            module_id = "bad-event"
            def on_event(self, core, event):
                raise ValueError("bad event")
        core = MockSoulCore()
        core.register_module(BadEvent())
        core.start()
        result = core.receive_event(Event(event_type="test"))
        self.assertEqual(result.status, "failed")
        self.assertIn("bad-event", result.error)
        self.assertEqual(core.state, "running")
        core.shutdown()

    def test_action_requires_policy(self):
        core = MockSoulCore()
        core.start()
        denied = core.deliver(ActionRequest(action_type="shell", target="host"))
        allowed = core.deliver(ExpressionIntent(text="hello"))
        self.assertFalse(denied.delivered)
        self.assertTrue(allowed.delivered)
        core.shutdown()


class ContextTests(unittest.TestCase):
    def test_personality_and_modules_in_context(self):
        core = make_core()
        core.start()
        bundle = core.build_context("session", "hello")
        self.assertEqual(bundle.personality["name"], "Your Character")
        self.assertIn("Character:", bundle.system_prompt())
        self.assertEqual(len(bundle.memories), 0)
        core.shutdown()

    def test_blank_personality_validation(self):
        with self.assertRaises(ValueError):
            BlankPersonalityModule({"name": "", "identity": "", "voice": ""})

    def test_memory_and_wish_modules(self):
        core = MockSoulCore()
        memory = InMemoryMemoryModule()
        memory.remember("fictional fact", tags=["test"])
        wishes = SimpleWishModule()
        wishes.add("fictional wish")
        core.register_module(personality())
        core.register_module(memory)
        core.register_module(wishes)
        core.start()
        bundle = core.build_context("s", "fictional")
        self.assertEqual(len(bundle.memories), 1)
        self.assertEqual(len(bundle.wishes), 1)
        core.shutdown()

    def test_replace_memory_module(self):
        class OtherMemory(Module):
            module_id = "memory"
            def contribute_context(self, core, session_id, user_text):
                return {"memories": [{"text": "replacement"}]}
        core = MockSoulCore()
        core.register_module(personality())
        core.register_module(OtherMemory())
        core.start()
        bundle = core.build_context("s", "x")
        self.assertEqual(bundle.memories[0]["text"], "replacement")
        core.shutdown()


class AdapterTests(unittest.TestCase):
    def test_local_chat(self):
        core = make_core()
        core.start()
        adapter = LocalChatAdapter(core, EchoLLMAdapter())
        adapter.start(core)
        intent = adapter.send_text("hello")
        self.assertEqual(intent.text, "[mock] hello")
        self.assertTrue(adapter.sent)
        core.shutdown()

    def test_mock_environment(self):
        core = make_core()
        core.start()
        env = MockEnvironmentAdapter(core)
        env.start(core)
        result = env.emit("hello")
        self.assertEqual(result.status, "processed")
        env.send(ExpressionIntent(text="reply"))
        self.assertEqual(env.outbound[-1]["text"], "reply")
        core.shutdown()


class IndependenceTests(unittest.TestCase):
    def test_no_original_project_path(self):
        forbidden = "D:" + "\\DSH\\" + "\u9cb8\u9c7c\u5a18\u89d2\u8272"
        for path in ROOT.rglob("*"):
            if path.is_file() and path.suffix in {".py", ".md", ".json", ".toml", ".txt"}:
                if "__pycache__" in path.parts or ".local-security" in path.parts:
                    # .local-security is gitignored release-tooling, not the
                    # published framework tree.
                    continue
                text = path.read_text(encoding="utf-8", errors="ignore")
                self.assertNotIn(forbidden, text, str(path))
                self.assertNotIn("\u9cb8\u9c7c\u5a18", text, str(path))

    def test_minimal_example_runs(self):
        proc = subprocess.run(
            [sys.executable, "-m", "examples.minimal_character.run"],
            cwd=ROOT, capture_output=True, text=True, timeout=20,
        )
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertIn("[mock]", proc.stdout)
        self.assertIn("running", proc.stdout)

    def test_template_is_valid_json(self):
        data = json.loads(TEMPLATE.read_text(encoding="utf-8"))
        self.assertEqual(data["name"], "Your Character")


if __name__ == "__main__":
    unittest.main()
