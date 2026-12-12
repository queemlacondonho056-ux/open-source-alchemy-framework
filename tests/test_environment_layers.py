"""Environment layer / channel coordinator and timestamp contract tests."""

from __future__ import annotations

import unittest

from oaf import (
    ChannelCoordinator,
    ChannelRequest,
    ChannelSpec,
    EnvironmentLayer,
    Event,
    UnknownChannelError,
    normalize_timestamp,
    parse_timestamp,
    timestamp_key,
    utcnow,
)


class TimestampTests(unittest.TestCase):
    def test_utcnow_is_aware_and_millisecond(self):
        value = utcnow()
        self.assertTrue(value.endswith("+00:00"))
        self.assertIn(".", value)
        self.assertIsNotNone(parse_timestamp(value).utcoffset())

    def test_naive_import_is_normalized_to_utc(self):
        value = normalize_timestamp("2026-12-13T00:34:50.123")
        self.assertEqual(value, "2026-12-13T00:34:50.123+00:00")

    def test_z_suffix_is_accepted(self):
        self.assertEqual(
            normalize_timestamp("2026-12-13T00:34:50.123Z"),
            "2026-12-13T00:34:50.123+00:00",
        )

    def test_sort_by_real_time_not_string(self):
        values = [
            "2026-12-13T00:34:50.123+00:00",
            "2026-12-13T08:34:50.123+08:00",
            "2026-12-13T00:34:51.000+00:00",
        ]
        self.assertEqual(
            sorted(values, key=timestamp_key),
            [values[0], values[1], values[2]],
        )

    def test_event_rejects_naive_timestamp(self):
        with self.assertRaises(ValueError):
            Event(event_type="message", timestamp="2026-12-13T00:34:50.123")


class ChannelCoordinatorTests(unittest.TestCase):
    def setUp(self):
        self.coordinator = ChannelCoordinator()
        self.coordinator.register(ChannelSpec(
            channel_id="desktop",
            layer=EnvironmentLayer.VIRTUAL_DIRECT,
            session_prefix="desktop",
            capabilities=("text_in", "text_out", "expression", "speech"),
            media=("image",),
            single_session=True,
        ))
        self.coordinator.register(ChannelSpec(
            channel_id="chat",
            layer=EnvironmentLayer.VIRTUAL_DIRECT,
            session_prefix="chat",
            capabilities=("text_in", "text_out", "image_in"),
            media=("image",),
            surfaces=("private", "semi"),
            aliases=("chat-alias",),
        ))
        self.coordinator.register(ChannelSpec(
            channel_id="social",
            layer=EnvironmentLayer.SOCIAL,
            session_prefix="social",
            capabilities=("text_in", "text_out"),
            surfaces=("public",),
            default_surface="public",
        ))

    def test_alias_session_and_surface(self):
        route = self.coordinator.route(ChannelRequest(
            channel="chat-alias", peer_id="user-42"))
        self.assertEqual(route.channel_id, "chat")
        self.assertEqual(route.session_id, "chat:user-42")
        self.assertEqual(route.surface, "private")
        self.assertEqual(route.layer, EnvironmentLayer.VIRTUAL_DIRECT)

    def test_single_session_channel(self):
        route = self.coordinator.route(ChannelRequest(
            channel="desktop", peer_id="ignored"))
        self.assertEqual(route.session_id, "desktop")

    def test_public_channel_requires_public_surface(self):
        route = self.coordinator.route(ChannelRequest(channel="social"))
        self.assertEqual(route.surface, "public")
        with self.assertRaises(ValueError):
            self.coordinator.route(ChannelRequest(
                channel="social", surface_hint="private"))

    def test_private_channel_cannot_escalate(self):
        with self.assertRaises(ValueError):
            self.coordinator.route(ChannelRequest(
                channel="chat", surface_hint="public"))

    def test_unknown_channel(self):
        with self.assertRaises(UnknownChannelError):
            self.coordinator.resolve("missing")

    def test_duplicate_channel_and_alias(self):
        with self.assertRaises(ValueError):
            self.coordinator.register(ChannelSpec(
                channel_id="desktop",
                layer=EnvironmentLayer.VIRTUAL_DIRECT,
                session_prefix="other",
            ))
        with self.assertRaises(ValueError):
            self.coordinator.register(ChannelSpec(
                channel_id="other",
                layer=EnvironmentLayer.SOCIAL,
                session_prefix="other",
                aliases=("chat-alias",),
            ))

    def test_route_keeps_idempotency_and_trace(self):
        route = self.coordinator.route(ChannelRequest(
            channel="chat", peer_id="u1", idempotency_key="message-7",
            attachments=("image:sha256:abc",),
        ))
        self.assertEqual(route.idempotency_key, "message-7")
        self.assertEqual(route.attachments, ("image:sha256:abc",))
        self.assertTrue(route.trace_id.startswith("trace_"))

    def test_describe_is_policy_only(self):
        rows = self.coordinator.describe()
        self.assertEqual({row["channel_id"] for row in rows},
                         {"desktop", "chat", "social"})
        self.assertTrue(all("layer" in row for row in rows))


if __name__ == "__main__":
    unittest.main()
