"""Environment layers and the channel coordinator contract.

The framework distinguishes three environment layers:

* embodied — physical sensors/actuators; the model never drives them directly;
* virtual-direct — a carrier that faces the user in real time;
* social — public or semi-public platforms with rate, approval and provenance.

A :class:`ChannelCoordinator` maps an adapter's request to a stable session,
surface and layer. It deliberately does **not** build prompts, call a model,
read memory, or perform platform I/O. Those belong to the core, modules and
adapters respectively.
"""
from __future__ import annotations

import re
from dataclasses import dataclass, field
from enum import Enum
from typing import Any

from .protocols import new_id

_CHANNEL_RE = re.compile(r"^[a-z][a-z0-9_.-]*$")
_SURFACES = {"private", "semi", "public"}


class EnvironmentLayer(str, Enum):
    EMBODIED = "embodied"
    VIRTUAL_DIRECT = "virtual-direct"
    SOCIAL = "social"


class UnknownChannelError(KeyError):
    """Raised when a request names a channel that is not registered."""


@dataclass(frozen=True, slots=True)
class ChannelSpec:
    """Static description of one environment channel.

    ``surfaces`` is the maximum visibility this channel may expose. A request
    may narrow it (private -> private), but never widen it.
    """

    channel_id: str
    layer: EnvironmentLayer
    session_prefix: str
    capabilities: tuple[str, ...] = ("text_in", "text_out")
    surfaces: tuple[str, ...] = ("private",)
    media: tuple[str, ...] = ()
    aliases: tuple[str, ...] = ()
    single_session: bool = False
    default_surface: str = "private"

    def __post_init__(self) -> None:
        if not _CHANNEL_RE.match(self.channel_id):
            raise ValueError(f"invalid channel_id: {self.channel_id!r}")
        if not _CHANNEL_RE.match(self.session_prefix):
            raise ValueError(f"invalid session_prefix: {self.session_prefix!r}")
        if not isinstance(self.layer, EnvironmentLayer):
            raise ValueError("layer must be an EnvironmentLayer")
        for group in (self.capabilities, self.surfaces, self.media, self.aliases):
            if not isinstance(group, tuple) or not all(
                    isinstance(item, str) and item for item in group):
                raise ValueError("capabilities/surfaces/media/aliases must be non-empty strings")
        if not self.surfaces or not set(self.surfaces) <= _SURFACES:
            raise ValueError("surfaces must be a non-empty subset of private/semi/public")
        if self.default_surface not in self.surfaces:
            raise ValueError("default_surface must be listed in surfaces")
        if any(alias and not _CHANNEL_RE.match(alias) for alias in self.aliases):
            raise ValueError("aliases must be valid channel ids")

    def session_for(self, peer_id: str = "") -> str:
        peer = (peer_id or "").strip()
        if self.single_session or not peer:
            return self.session_prefix
        return f"{self.session_prefix}:{peer}"


@dataclass(frozen=True, slots=True)
class ChannelRequest:
    channel: str
    peer_id: str = ""
    text: str = ""
    surface_hint: str = ""
    idempotency_key: str = ""
    attachments: tuple[str, ...] = ()
    metadata: dict[str, Any] = field(default_factory=dict)


@dataclass(frozen=True, slots=True)
class ChannelRoute:
    trace_id: str
    channel_id: str
    layer: EnvironmentLayer
    session_id: str
    surface: str
    capabilities: tuple[str, ...]
    media: tuple[str, ...]
    idempotency_key: str = ""
    attachments: tuple[str, ...] = ()

    def as_dict(self) -> dict[str, Any]:
        return {
            "trace_id": self.trace_id,
            "channel_id": self.channel_id,
            "layer": self.layer.value,
            "session_id": self.session_id,
            "surface": self.surface,
            "capabilities": list(self.capabilities),
            "media": list(self.media),
            "idempotency_key": self.idempotency_key,
            "attachments": list(self.attachments),
        }


class ChannelCoordinator:
    """Resolve channel, layer, session and visibility before the core sees a turn.

    This is a policy-only object. It never calls a model and never writes state.
    Adapters may run in separate processes; the coordinator is a small library
    that keeps their naming and privacy rules identical.
    """

    def __init__(self) -> None:
        self._specs: dict[str, ChannelSpec] = {}
        self._aliases: dict[str, str] = {}

    def register(self, spec: ChannelSpec) -> None:
        if spec.channel_id in self._specs or spec.channel_id in self._aliases:
            raise ValueError(f"duplicate channel: {spec.channel_id}")
        for alias in spec.aliases:
            if alias in self._aliases or alias in self._specs:
                raise ValueError(f"duplicate channel alias: {alias}")
        self._specs[spec.channel_id] = spec
        for alias in spec.aliases:
            self._aliases[alias] = spec.channel_id

    def resolve(self, channel: str) -> ChannelSpec:
        key = self._aliases.get(channel, channel)
        spec = self._specs.get(key)
        if spec is None:
            raise UnknownChannelError(channel)
        return spec

    def route(self, request: ChannelRequest) -> ChannelRoute:
        spec = self.resolve(request.channel)
        surface = request.surface_hint or spec.default_surface
        if surface not in spec.surfaces:
            raise ValueError(
                f"surface {surface!r} is not allowed for channel {spec.channel_id!r}"
            )
        return ChannelRoute(
            trace_id=new_id("trace"),
            channel_id=spec.channel_id,
            layer=spec.layer,
            session_id=spec.session_for(request.peer_id),
            surface=surface,
            capabilities=spec.capabilities,
            media=spec.media,
            idempotency_key=request.idempotency_key,
            attachments=request.attachments,
        )

    def describe(self) -> list[dict[str, Any]]:
        return [
            {
                "channel_id": spec.channel_id,
                "layer": spec.layer.value,
                "session_prefix": spec.session_prefix,
                "capabilities": list(spec.capabilities),
                "surfaces": list(spec.surfaces),
                "media": list(spec.media),
                "aliases": list(spec.aliases),
            }
            for spec in self._specs.values()
        ]
