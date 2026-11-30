"""Hardening tests for runtime guards and stateful protocol rules."""

from __future__ import annotations

import json
import unittest
from pathlib import Path

from oaf import (
    ActionFeedback,
    ActionRequest,
    AdapterStatus,
    AudioPlaybackEvent,
    Event,
    EventResult,
    ExpressionIntent,
    MockDesktopPetAdapter,
    MockSoulCore,
    SpeechIntent,
    VisemeEvent,
)
from oaf.adapters.state import AudioPlaybackTracker, ProtocolStateError, VisemeSequenceTracker
from oaf.modules.personality import BlankPersonalityModule

ROOT = Path(__file__).resolve().parents[1]


class ProtocolValidationTests(unittest.TestCase):
    def test_speech_rejects_empty_text(self):
        with self.assertRaises(ValueError):
            SpeechIntent(text="")
        self.assertEqual(SpeechIntent(text="hi").text, "hi")

    def test_viseme_rejects_invalid_time_and_sequence(self):
        with self.assertRaises(ValueError):
            VisemeEvent(viseme_id="v", start_ms=-1, duration_ms=100)
        with self.assertRaises(ValueError):
            VisemeEvent(viseme_id="v", start_ms=0, duration_ms=0)
        with self.assertRaises(ValueError):
            VisemeEvent(viseme_id="v", start_ms=0, duration_ms=100, sequence=-1)
        with self.assertRaises(ValueError):
            VisemeEvent(viseme_id="v", start_ms=True, duration_ms=100)

    def test_feedback_rejects_invalid_status(self):
        with self.assertRaises(ValueError):
            ActionFeedback(request_id="a", status="bogus")
        self.assertEqual(ActionFeedback(request_id="a").status, "accepted")

    def test_audio_rejects_invalid_state_and_negative_time(self):
        with self.assertRaises(ValueError):
            AudioPlaybackEvent(state="bogus")
        with self.assertRaises(ValueError):
            AudioPlaybackEvent(state="started", timestamp_ms=-1)

    def test_event_result_top_level_and_schema(self):
        item = EventResult(event_id="e", status="processed")
        self.assertEqual(item.status, "processed")
        with self.assertRaises(ValueError):
            EventResult(event_id="e", status="bogus")
        schema = json.loads((ROOT / "protocols" / "events" /
                             "event-result.schema.json").read_text(encoding="utf-8"))
        self.assertEqual(set(schema["required"]),
                         {"event_id", "status", "outputs", "error", "duplicate"})

    def test_event_status_validation(self):
        with self.assertRaises(ValueError):
            Event(event_type="x", status="bogus")


class PlaybackStateTests(unittest.TestCase):
    def setUp(self):
        self.tracker = AudioPlaybackTracker()

    def emit(self, state, ts=0, speech="s", session="x"):
        return self.tracker.apply(AudioPlaybackEvent(
            state=state, playback_id="p", speech_id=speech,
            session_id=session, timestamp_ms=ts))

    def test_happy_path(self):
        for index, state in enumerate(("queued", "started", "paused",
                                       "resumed", "completed")):
            self.assertTrue(self.emit(state, index)["ok"])
        self.assertEqual(self.tracker.state_of("p"), "completed")

    def test_terminal_states_do_not_reopen(self):
        for terminal in ("completed", "stopped", "failed"):
            tracker = AudioPlaybackTracker()
            tracker.apply(AudioPlaybackEvent(state="queued", playback_id="p"))
            tracker.apply(AudioPlaybackEvent(state="started", playback_id="p"))
            tracker.apply(AudioPlaybackEvent(state=terminal, playback_id="p"))
            with self.assertRaises(ProtocolStateError):
                tracker.apply(AudioPlaybackEvent(state="started", playback_id="p"))

    def test_illegal_initial_state(self):
        with self.assertRaises(ProtocolStateError):
            self.emit("started")

    def test_duplicate_state_is_idempotent(self):
        self.emit("queued")
        self.emit("started", 1)
        result = self.emit("started", 2)
        self.assertTrue(result["duplicate"])

    def test_old_timestamp_rejected(self):
        self.emit("queued", 10)
        with self.assertRaises(ProtocolStateError):
            self.emit("started", 9)

    def test_session_mismatch_rejected(self):
        self.emit("queued", 0, session="a")
        with self.assertRaises(ProtocolStateError):
            self.emit("started", 1, session="b")


class VisemeSequenceTests(unittest.TestCase):
    def test_gaps_allowed_and_backwards_rejected(self):
        tracker = VisemeSequenceTracker()
        tracker.apply(VisemeEvent(viseme_id="a", start_ms=0, duration_ms=10,
                                  sequence=0, speech_id="s", session_id="x"))
        tracker.apply(VisemeEvent(viseme_id="b", start_ms=10, duration_ms=10,
                                  sequence=3, speech_id="s", session_id="x"))
        with self.assertRaises(ProtocolStateError):
            tracker.apply(VisemeEvent(viseme_id="c", start_ms=20, duration_ms=10,
                                      sequence=2, speech_id="s", session_id="x"))

    def test_duplicate_and_conflicting_sequence(self):
        tracker = VisemeSequenceTracker()
        e = VisemeEvent(viseme_id="a", start_ms=0, duration_ms=10,
                        sequence=1, speech_id="s", session_id="x")
        self.assertFalse(tracker.apply(e)["duplicate"])
        self.assertTrue(tracker.apply(e)["duplicate"])
        with self.assertRaises(ProtocolStateError):
            tracker.apply(VisemeEvent(viseme_id="b", start_ms=10, duration_ms=10,
                                      sequence=1, speech_id="s", session_id="x"))

    def test_different_speech_sequences_are_independent(self):
        tracker = VisemeSequenceTracker()
        tracker.apply(VisemeEvent(viseme_id="a", start_ms=0, duration_ms=10,
                                  sequence=5, speech_id="s1", session_id="x"))
        tracker.apply(VisemeEvent(viseme_id="b", start_ms=0, duration_ms=10,
                                  sequence=0, speech_id="s2", session_id="x"))
        self.assertEqual(tracker.last_sequence("x", "s2"), 0)


class CapabilityTests(unittest.TestCase):
    def setUp(self):
        core = MockSoulCore()
        core.register_module(BlankPersonalityModule({
            "name": "N", "identity": "I", "voice": "V"}))
        core.start()
        self.core = core
        self.adapter = MockDesktopPetAdapter(core)
        self.adapter.start(core)

    def tearDown(self):
        self.adapter.stop()
        self.core.shutdown()

    def test_text_only_rejects_speech_and_action(self):
        self.adapter.capabilities = ("text",)
        speech = self.adapter.send(SpeechIntent(text="hi"))
        action = self.adapter.send(ActionRequest(action_type="wave"))
        self.assertFalse(speech["ok"])
        self.assertEqual(speech["capability"], "speech")
        self.assertFalse(action["ok"])
        self.assertEqual(action["capability"], "action")

    def test_expression_requires_expression_capability(self):
        self.adapter.capabilities = ("text",)
        result = self.adapter.send(ExpressionIntent(text="x"))
        self.assertFalse(result["ok"])
        self.assertEqual(result["capability"], "expression")

    def test_audio_and_viseme_require_capabilities(self):
        self.adapter.capabilities = ("text",)
        playback = self.adapter.send(AudioPlaybackEvent(state="queued"))
        viseme = self.adapter.send(VisemeEvent(viseme_id="v", start_ms=0,
                                               duration_ms=10))
        self.assertFalse(playback["ok"])
        self.assertFalse(viseme["ok"])
        self.assertEqual(playback["capability"], "audio_playback")
        self.assertEqual(viseme["capability"], "viseme")

    def test_supported_false_and_missing(self):
        self.adapter.capabilities = ("text", "speech")
        self.adapter.unsupported_capabilities = ("speech",)
        result = self.adapter.send(SpeechIntent(text="hi"))
        self.assertFalse(result["ok"])
        self.adapter.capabilities = ("text",)
        result = self.adapter.send(SpeechIntent(text="hi"))
        self.assertFalse(result["ok"])

    def test_text_receive_requires_text(self):
        self.adapter.capabilities = ()
        result = self.adapter.receive_text("hi")
        self.assertEqual(result.status, "failed")


class StatusTests(unittest.TestCase):
    def test_adapter_status_is_typed_and_mapping_compatible(self):
        core = MockSoulCore()
        core.register_module(BlankPersonalityModule({
            "name": "N", "identity": "I", "voice": "V"}))
        core.start()
        adapter = MockDesktopPetAdapter(core)
        adapter.start(core)
        status = adapter.status()
        self.assertIsInstance(status, AdapterStatus)
        self.assertEqual(status["connection_state"], "connected")
        self.assertTrue(status.healthy)
        self.assertEqual(status.lifecycle, "started")
        adapter.stop()
        core.shutdown()


if __name__ == "__main__":
    unittest.main()
