"""Extensibility and multi-character examples tests."""

from __future__ import annotations

import json
import unittest

from examples.custom_environment.adapter import CustomEnvironmentAdapter
from examples.custom_llm.adapter import LLMAdapterError, OpenAICompatibleAdapter
from examples.custom_modules.modules import CustomMemory, CustomPersonality, CustomWishes
from examples.multi_character.character import build_pair
from oaf import (
    ActionRequest,
    AdapterStatus,
    AudioPlaybackEvent,
    BlankPersonalityModule,
    EchoLLMAdapter,
    Event,
    ExpressionIntent,
    MockSoulCore,
    SpeechIntent,
    VisemeEvent,
)
from oaf import resources


class ResourceTests(unittest.TestCase):
    def test_protocol_resource_is_readable(self):
        schema = resources.protocol_json("events", "event.schema.json")
        self.assertEqual(schema["title"], "Alchemy Event v0.1")

    def test_blank_personality_resource_is_readable(self):
        data = resources.blank_personality_data()
        self.assertEqual(data["name"], "Your Character")
        module = BlankPersonalityModule(data)
        self.assertEqual(module.data["identity"], data["identity"])

    def test_all_public_schemas_are_resources(self):
        root = resources.protocol_file()
        names = {path.name for path in root.rglob("*.json")}
        self.assertIn("event.schema.json", names)
        self.assertIn("adapter-status.schema.json", names)


class CustomModuleTests(unittest.TestCase):
    def test_custom_modules_register_and_replace(self):
        core = MockSoulCore()
        personality = CustomPersonality()
        memory = CustomMemory()
        wishes = CustomWishes()
        memory.remember("a separate fact")
        wishes.add("a separate wish")
        core.register_module(personality)
        core.register_module(memory)
        core.register_module(wishes)
        core.start()
        bundle = core.build_context("custom", "a separate")
        self.assertEqual(bundle.personality["name"], "Aster")
        self.assertEqual(bundle.memories[0]["text"], "a separate fact")
        self.assertEqual(bundle.wishes[0]["title"], "a separate wish")
        core.shutdown()

    def test_custom_modules_do_not_use_private_names(self):
        self.assertNotIn("\u9cb8\u9c7c\u5a18",
                         json.dumps(__import__("examples.custom_modules.modules", fromlist=["*"]).__dict__, default=str))


class CustomLLMTests(unittest.TestCase):
    def test_mock_transport_success(self):
        def transport(url, headers, payload, timeout):
            self.assertTrue(url.endswith("/chat/completions"))
            self.assertEqual(payload["model"], "demo")
            return {"choices": [{"message": {"content": "mock reply"}}]}

        adapter = OpenAICompatibleAdapter("demo", transport=transport)
        self.assertEqual(adapter.complete([{"role": "user", "content": "hi"}]), "mock reply")

    def test_mock_transport_error(self):
        def transport(url, headers, payload, timeout):
            raise TimeoutError("simulated")

        adapter = OpenAICompatibleAdapter("demo", transport=transport)
        with self.assertRaises(LLMAdapterError):
            adapter.complete([{"role": "user", "content": "hi"}])

    def test_missing_key_without_transport(self):
        adapter = OpenAICompatibleAdapter("demo", api_key_env="PHASE61_TEST_VALUE")
        with self.assertRaises(LLMAdapterError):
            adapter.complete([{"role": "user", "content": "hi"}])


class CustomEnvironmentTests(unittest.TestCase):
    def setUp(self):
        self.core = MockSoulCore()
        self.core.register_module(CustomPersonality())
        self.core.start()
        self.env = CustomEnvironmentAdapter(self.core)

    def tearDown(self):
        self.env.stop()
        self.core.shutdown()

    def test_lifecycle_and_status(self):
        self.env.start(self.core)
        self.assertIsInstance(self.env.status(), AdapterStatus)
        self.assertEqual(self.env.status().connection_state, "connected")
        self.env.reconnect()
        self.assertEqual(self.env.status().connection_state, "connected")
        self.env.stop()
        self.assertEqual(self.env.status().connection_state, "disconnected")

    def test_text_and_expression(self):
        self.env.start(self.core)
        self.assertEqual(self.env.receive_text("hello").status, "processed")
        self.assertTrue(self.env.send(ExpressionIntent(text="hello"))["ok"])

    def test_action_and_denied(self):
        self.env.start(self.core)
        allowed = self.env.send(ActionRequest(action_type="expression", approved=True))
        denied = self.env.send(ActionRequest(action_type="shell", approved=True))
        self.assertEqual(allowed["status"], "completed")
        self.assertEqual(denied["status"], "denied")

    def test_speech_playback_viseme(self):
        self.env.start(self.core)
        self.assertTrue(self.env.send(SpeechIntent(text="hello", voice_id="demo"))["ok"])
        self.assertTrue(self.env.send(AudioPlaybackEvent(state="started"))["ok"])
        self.assertTrue(self.env.send(VisemeEvent(viseme_id="v", start_ms=0,
                                                  duration_ms=10))["ok"])
        self.assertGreaterEqual(len(self.env.events), 4)


class MultiCharacterTests(unittest.TestCase):
    def test_two_characters_are_isolated(self):
        a, b = build_pair()
        try:
            self.assertIsNot(a.core, b.core)
            self.assertIsNot(a.memory, b.memory)
            self.assertIsNot(a.wishes, b.wishes)
            a.memory.remember("only A remembers this")
            b.memory.remember("only B remembers this")
            a.wishes.add("only A wish")
            b.wishes.add("only B wish")
            ca = a.core.build_context("a", "only A")
            cb = b.core.build_context("b", "only B")
            self.assertIn("only A remembers this", json.dumps(ca.memories, ensure_ascii=False))
            self.assertNotIn("only B remembers this", json.dumps(ca.memories, ensure_ascii=False))
            self.assertIn("only B remembers this", json.dumps(cb.memories, ensure_ascii=False))
            self.assertNotIn("only A remembers this", json.dumps(cb.memories, ensure_ascii=False))
            self.assertNotEqual(a.llm.adapter_id, b.llm.adapter_id)
            self.assertIsNot(a.env, b.env)
            a.core.shutdown()
            self.assertEqual(a.core.state, "stopped")
            self.assertEqual(b.core.state, "running")
            b.core.shutdown()
        finally:
            if a.core.state != "stopped":
                a.core.shutdown()
            if b.core.state != "stopped":
                b.core.shutdown()

    def test_event_streams_are_independent(self):
        a, b = build_pair()
        try:
            a.core.receive_event(Event(event_type="test", event_id="a-event"))
            b.core.receive_event(Event(event_type="test", event_id="b-event"))
            self.assertIn("a-event", a.core.events.seen)
            self.assertNotIn("a-event", b.core.events.seen)
            self.assertIn("b-event", b.core.events.seen)
        finally:
            a.core.shutdown()
            b.core.shutdown()


if __name__ == "__main__":
    unittest.main()
