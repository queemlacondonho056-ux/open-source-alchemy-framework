"""Optional policies for autonomy, proactive speech, and outbound actions.

Transport and platform behavior stay in environment adapters. These policies
only answer "should this happen now?" and "is this allowed?".
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, time, timedelta
from typing import Any


def _parse(value: str | None) -> datetime | None:
    if not value:
        return None
    try:
        return datetime.fromisoformat(str(value))
    except ValueError:
        return None


def _clock(value: str) -> time:
    try:
        return time.fromisoformat(str(value))
    except ValueError as exc:
        raise ValueError(f"invalid clock value: {value!r}") from exc


def _inside_quiet(now: datetime, start: time, end: time) -> bool:
    current = now.timetz().replace(tzinfo=None)
    if start <= end:
        return start <= current < end
    return current >= start or current < end


@dataclass(frozen=True, slots=True)
class ProactiveDecision:
    should_speak: bool
    reasons: list[str] = field(default_factory=list)
    score: float = 0.0

    def to_dict(self) -> dict[str, Any]:
        return {"should_speak": self.should_speak, "reasons": list(self.reasons),
                "score": self.score}


@dataclass(frozen=True, slots=True)
class ProactivePolicy:
    quiet_start: str = "23:30"
    quiet_end: str = "08:00"
    cooldown_minutes: int = 240
    daily_limit: int = 2
    recent_user_minutes: int = 45
    threshold: float = 0.62

    def __post_init__(self) -> None:
        if self.cooldown_minutes < 0 or self.daily_limit < 0:
            raise ValueError("cooldown and daily limit must be >= 0")
        if self.recent_user_minutes < 0:
            raise ValueError("recent_user_minutes must be >= 0")
        if not 0.0 <= self.threshold <= 1.0:
            raise ValueError("threshold must be in [0, 1]")
        _clock(self.quiet_start)
        _clock(self.quiet_end)

    def check(self, now: datetime, score: float, *,
              last_spoken_at: str | None = None,
              today_count: int = 0,
              last_user_at: str | None = None) -> ProactiveDecision:
        reasons: list[str] = []
        if _inside_quiet(now, _clock(self.quiet_start), _clock(self.quiet_end)):
            reasons.append("quiet hours")
        if today_count >= self.daily_limit:
            reasons.append("daily limit reached")
        if score < self.threshold:
            reasons.append("score below threshold")
        last_spoken = _parse(last_spoken_at)
        if last_spoken and now - last_spoken < timedelta(minutes=self.cooldown_minutes):
            reasons.append("cooldown active")
        last_user = _parse(last_user_at)
        if last_user and now - last_user < timedelta(minutes=self.recent_user_minutes):
            reasons.append("user was recently active")
        return ProactiveDecision(not reasons, reasons, round(float(score), 3))


@dataclass(frozen=True, slots=True)
class WishCandidate:
    title: str
    category: str = "general"
    priority: float = 0.5
    urgency: float = 0.5
    confidence: float = 0.5
    plan: tuple[str, ...] = ()
    evidence: tuple[str, ...] = ()

    def __post_init__(self) -> None:
        if not self.title.strip():
            raise ValueError("wish title must not be empty")
        for name in ("priority", "urgency", "confidence"):
            value = getattr(self, name)
            if not 0.0 <= float(value) <= 1.0:
                raise ValueError(f"{name} must be in [0, 1]")


@dataclass(frozen=True, slots=True)
class AutonomyPolicy:
    auto_activate: bool = True
    max_active: int = 2
    min_score: float = 0.55
    min_interval_minutes: int = 180

    def score(self, candidate: WishCandidate,
              needs: dict[str, float] | None = None) -> float:
        need = float((needs or {}).get(candidate.category, 0.0))
        value = (candidate.confidence * 0.5 + candidate.priority * 0.3
                 + candidate.urgency * 0.2 + max(0.0, min(1.0, need)) * 0.1)
        return round(value, 3)

    def choose(self, candidates: list[WishCandidate], *, active_count: int,
               now: datetime, last_activated_at: str | None = None,
               needs: dict[str, float] | None = None) -> dict[str, Any]:
        if not self.auto_activate:
            return {"activate": False, "reason": "auto activation disabled"}
        if active_count >= self.max_active:
            return {"activate": False, "reason": "active wish limit reached"}
        last = _parse(last_activated_at)
        if last and now - last < timedelta(minutes=self.min_interval_minutes):
            return {"activate": False, "reason": "activation interval active"}
        ranked = sorted(candidates, key=lambda item: self.score(item, needs), reverse=True)
        if not ranked:
            return {"activate": False, "reason": "no candidates"}
        chosen = ranked[0]
        score = self.score(chosen, needs)
        if score < self.min_score:
            return {"activate": False, "reason": "score below threshold",
                    "score": score, "title": chosen.title}
        return {"activate": True, "candidate": chosen, "score": score}


@dataclass(frozen=True, slots=True)
class OutboundPolicy:
    allow_proactive: bool = True
    public_requires_approval: bool = True
    require_ai_disclosure: bool = True

    def check(self, kind: str, *, approved: bool = False,
              ai_disclosed: bool = False) -> tuple[bool, str]:
        if kind == "proactive_message" and not self.allow_proactive:
            return False, "proactive messages are disabled"
        if kind == "public_publish" and self.public_requires_approval and not approved:
            return False, "public output requires human approval"
        if self.require_ai_disclosure and kind in {
            "public_publish", "public_reply", "proactive_message",
        } and not ai_disclosed:
            return False, "AI disclosure is required"
        return True, "allowed"
