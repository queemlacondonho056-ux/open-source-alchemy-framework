"""Desktop pet carrier-neutral interface tests."""

from __future__ import annotations

import unittest
from pathlib import Path

from oaf import (
    ActionRequest,
    BlankPersonalityModule,
    ConnectionState,
    ExpressionIntent,
    MockDesktopPetAdapter,
    MockSoulCore,
    SpeechIntent,
    VisemeEvent,
)

ROOT = Path(__file__).resolve().parents[1]


class DesktopPetTests(unittest.TestCase):
    def setUp(self):
        self.core = MockSoulCore()
        self.core.register_module(BlankPersonalityModule.from_file(
            ROOT / "templates" / "blank_personality" / "personality.json"))
        self.core.init()
        self.core.start()
        self.adapter = MockDesktopPetAdapter(self.core)
        self.adapter.start(self.core)

    def tearDown(self):
        self.adapter.stop()
        self.core.shutdown()

    def test_capability_discovery(self):
        names = {item["name"] for item in
                 (x.to_dict() for x in self.adapter.capability_descriptors())}
        self.assertIn("text", names)
        self.assertIn("speech", names)
        self.assertIn("viseme", names)
        self.assertIn("action", names)

    def test_text_event_and_status(self):
        result = self.adapter.receive_text("hello", "s1")
        self.assertEqual(result.status, "processed")
        self.assertEqual(self.adapter.received_text[-1], "hello")
        self.assertEqual(self.adapter.status()["connection_state"], "connected")

    def test_expression_delivery(self):
        out = self.adapter.send_text("hello", "s1")
        self.assertTrue(out["ok"])
        self.assertEqual(self.adapter.outbound[-1]["text"], "hello")

    def test_action_allowed_and_denied(self):
        allowed = self.adapter.send(ActionRequest(
            action_type="expression", target="avatar", approved=True,
            metadata={"session_id": "s1"}))
        self.assertEqual(allowed["status"], "completed")
        denied = self.adapter.send(ActionRequest(
            action_type="shell", target="host", approved=True,
            metadata={"session_id": "s1"}))
        self.assertEqual(denied["status"], "denied")

    def test_speech_playback_and_viseme(self):
        result = self.adapter.send(SpeechIntent(text="hello", session_id="s1"))
        self.assertTrue(result["simulated_playback"])
        states = [item["state"] for item in self.adapter.playback_events]
        self.assertEqual(states, ["queued", "started", "completed"])
        self.assertGreaterEqual(len(self.adapter.viseme_events), 1)
        self.assertEqual(self.adapter.viseme_events[0]["start_ms"], 0)

    def test_viseme_time_contract(self):
        event = VisemeEvent(viseme_id="a", start_ms=100, duration_ms=50,
                            sequence=1, session_id="s1")
        result = self.adapter.send(event)
        self.assertEqual(result["event"]["start_ms"], 100)
        self.assertEqual(result["event"]["duration_ms"], 50)

    def test_reconnect_states(self):
        self.adapter.disconnect()
        self.assertEqual(self.adapter.connection_state, ConnectionState.DISCONNECTED)
        self.adapter.reconnect()
        self.assertEqual(self.adapter.connection_state, ConnectionState.CONNECTED)

    def test_initialize_alias(self):
        adapter = MockDesktopPetAdapter(self.core)
        adapter.initialize(self.core)
        self.assertTrue(adapter.started)
        self.assertEqual(adapter.connection_state, ConnectionState.CONNECTED)
        adapter.stop()


if __name__ == "__main__":
    unittest.main()
