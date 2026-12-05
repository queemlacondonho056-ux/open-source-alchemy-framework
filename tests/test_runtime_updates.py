"""Tests for optional persistence, policies and continuity contracts."""

from __future__ import annotations

import json
import tempfile
import unittest
from datetime import datetime, timedelta, timezone
from pathlib import Path

from oaf import (
    AutonomyPolicy,
    ContextAssembler,
    ContextPolicy,
    ContinuityAnchor,
    Event,
    JsonlEventStore,
    JsonMemoryStore,
    JsonSessionStore,
    OutboundPolicy,
    ProactivePolicy,
    WishCandidate,
)
from oaf.migrations import STATE_SCHEMA_VERSION, migrate_document


class SessionStoreTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.store = JsonSessionStore(self.tmp.name)

    def tearDown(self):
        self.tmp.cleanup()

    def test_append_load_reset(self):
        self.store.append("s", "user", "hello")
        self.store.append("s", "assistant", "hi")
        self.assertEqual([row["content"] for row in self.store.load("s")], ["hello", "hi"])
        self.store.reset("s")
        self.assertEqual(self.store.load("s"), [])

    def test_summary_and_compaction(self):
        for index in range(16):
            self.store.append("s", "user", f"row {index} " + "x" * 800)
        result = self.store.compact("s", keep_recent=2, max_chars=1000,
                                    summarizer=lambda rows: f"summarized {len(rows)}")
        self.assertTrue(result["compacted"])
        self.assertEqual(self.store.summary("s"), "summarized 12")
        self.assertEqual(len(self.store.load("s")), 4)

    def test_sessions_are_isolated(self):
        self.store.append("a", "user", "only a")
        self.store.append("b", "user", "only b")
        self.assertNotEqual(self.store.load("a"), self.store.load("b"))


class EventStoreTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.store = JsonlEventStore(Path(self.tmp.name) / "events.jsonl")

    def tearDown(self):
        self.tmp.cleanup()

    def test_append_dedupe_and_replay(self):
        first = Event(event_type="message", session_id="a")
        second = Event(event_type="message", session_id="b")
        self.assertTrue(self.store.append(first))
        self.assertFalse(self.store.append(first))
        self.assertTrue(self.store.append(second))
        self.assertEqual(len(self.store.replay()), 2)
        self.assertEqual([event.event_id for event in self.store.replay(session_id="b")],
                         [second.event_id])


class MemoryStoreTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.store = JsonMemoryStore(Path(self.tmp.name) / "memory.json")

    def tearDown(self):
        self.tmp.cleanup()

    def test_recall_and_lifecycle(self):
        first = self.store.remember("alpha fact", tags=["seed"], importance=0.9)
        second = self.store.remember("beta fact", tags=["other"])
        self.assertEqual(self.store.recall("alpha")[0].memory_id, first.memory_id)
        self.assertTrue(self.store.mark_used(first.memory_id))
        self.assertGreaterEqual(self.store.all()[0].use_count, 1)
        self.assertTrue(self.store.supersede(first.memory_id, second.memory_id))
        self.assertEqual(self.store.all()[0].status, "superseded")
        self.assertTrue(self.store.archive(second.memory_id))
        self.assertEqual(self.store.all()[1].status, "archived")


class ContextTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.store = JsonSessionStore(self.tmp.name)

    def tearDown(self):
        self.tmp.cleanup()

    def test_context_builds_summary_and_turns(self):
        for index in range(14):
            self.store.append("s", "user", f"row {index} " + "x" * 1200)
        assembler = ContextAssembler(
            self.store,
            ContextPolicy(history_turns=12, keep_recent_turns=2,
                          compact_after_chars=1000),
            summarizer=lambda rows: f"{len(rows)} older rows",
        )
        messages = assembler.build("s", "new question", "system")
        self.assertIn("Earlier conversation summary", messages[0]["content"])
        self.assertIn("older rows", messages[0]["content"])
        self.assertEqual(messages[-1], {"role": "user", "content": "new question"})


class PolicyTests(unittest.TestCase):
    def test_proactive_quiet_hours_and_cooldown(self):
        policy = ProactivePolicy(quiet_start="23:30", quiet_end="08:00",
                                 cooldown_minutes=60, threshold=0.6)
        late = datetime(2026, 1, 1, 23, 45, tzinfo=timezone.utc)
        self.assertFalse(policy.check(late, 0.9).should_speak)
        noon = datetime(2026, 1, 1, 12, 0, tzinfo=timezone.utc)
        recent = (noon - timedelta(minutes=10)).isoformat()
        decision = policy.check(noon, 0.9, last_spoken_at=recent)
        self.assertFalse(decision.should_speak)
        self.assertIn("cooldown active", decision.reasons)

    def test_autonomy_limits_and_choice(self):
        policy = AutonomyPolicy(max_active=1, min_score=0.1,
                                min_interval_minutes=60)
        candidates = [WishCandidate("lower", confidence=0.2),
                      WishCandidate("higher", confidence=0.9)]
        now = datetime(2026, 1, 1, 12, tzinfo=timezone.utc)
        result = policy.choose(candidates, active_count=0, now=now)
        self.assertTrue(result["activate"])
        self.assertEqual(result["candidate"].title, "higher")
        self.assertFalse(policy.choose(candidates, active_count=1, now=now)["activate"])

    def test_outbound_requires_disclosure(self):
        policy = OutboundPolicy()
        self.assertFalse(policy.check("public_publish", approved=True,
                                      ai_disclosed=False)[0])
        self.assertTrue(policy.check("public_publish", approved=True,
                                     ai_disclosed=True)[0])
        self.assertFalse(policy.check("proactive_message", ai_disclosed=False)[0])


class ContinuityAndMigrationTests(unittest.TestCase):
    def test_anchor_detects_change_and_round_trips(self):
        anchor = ContinuityAnchor.create({"personality": "blank", "seed": "abc"})
        self.assertTrue(anchor.matches({"personality": "blank", "seed": "abc"}))
        self.assertFalse(anchor.matches({"personality": "changed", "seed": "abc"}))
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "identity.json"
            anchor.save(path)
            loaded = ContinuityAnchor.load(path)
        self.assertEqual(loaded.fingerprint, anchor.fingerprint)

    def test_migrate_adds_lifecycle_fields(self):
        data = migrate_document("memory", {
            "schema_version": 1,
            "records": [{"memory_id": "m", "text": "x", "tags": [],
                         "importance": 0.5, "confidence": 0.5,
                         "source": "test", "status": "active",
                         "created_at": "2026-01-01T00:00:00+00:00"}],
        })
        self.assertEqual(data["schema_version"], STATE_SCHEMA_VERSION)
        self.assertEqual(data["records"][0]["use_count"], 0)
        self.assertIn("last_used_at", data["records"][0])


if __name__ == "__main__":
    unittest.main()
