"""Minimal proactive-policy example; no network or platform adapter."""

from __future__ import annotations

from datetime import datetime, timezone

from oaf import AutonomyPolicy, ProactivePolicy, WishCandidate


def main() -> None:
    now = datetime(2026, 1, 1, 12, 0, tzinfo=timezone.utc)
    proactive = ProactivePolicy(quiet_start="23:30", quiet_end="08:00")
    print("proactive=", proactive.check(now, 0.8).to_dict())

    autonomy = AutonomyPolicy(max_active=1)
    wish = WishCandidate("write a short note", confidence=0.9, priority=0.8)
    print("wish=", autonomy.choose([wish], active_count=0, now=now))


if __name__ == "__main__":
    main()
