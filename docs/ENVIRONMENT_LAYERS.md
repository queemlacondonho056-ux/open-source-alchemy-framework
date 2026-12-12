# Environment layers and channel coordination

This document describes the public interface layers of the framework. It is a
contract, not a claim that every connector is shipped. No character content is
part of this repository.

## Three layers

| Layer | Examples | What belongs there | What must not happen |
| --- | --- | --- | --- |
| **Embodied** | robot body, actuators, sensors, ROS-style control | hardware lifecycle, safety gate, command approval, feedback | a language model must not drive actuators directly |
| **Virtual-direct** | desktop pet, local chat, real-time voice, video call | direct user interaction, expressions, speech, media capture | an adapter must not build its own personality or memory |
| **Social** | public/semi-public platforms, comments, posts, other agents | platform auth, rate limits, approval, provenance, audit | no private context, no unattended public posting |

All three layers share one core identity. A layer is an environment boundary,
not a separate character.

## One core, many channels

```text
environment adapter
  → ChannelRequest
  → ChannelCoordinator
       - channel registry / aliases
       - layer
       - session naming
       - surface (private / semi / public)
       - capabilities and media
       - trace id, idempotency key
  → core (personality / memory / wishes)
  → expression intent
  → adapter.send()
```

`ChannelCoordinator` is a small library, not a new service. Adapters may run in
separate processes, but they must use the same coordinator rules so that the
same core cannot appear as different identities.

```python
from oaf import (
    ChannelCoordinator, ChannelRequest, ChannelSpec, EnvironmentLayer,
)

coordinator = ChannelCoordinator()
coordinator.register(ChannelSpec(
    channel_id="desktop",
    layer=EnvironmentLayer.VIRTUAL_DIRECT,
    session_prefix="desktop",
    capabilities=("text_in", "text_out", "expression", "speech"),
    media=("image",),
    single_session=True,
))
coordinator.register(ChannelSpec(
    channel_id="public-feed",
    layer=EnvironmentLayer.SOCIAL,
    session_prefix="social",
    capabilities=("text_in", "text_out"),
    surfaces=("public",),
    default_surface="public",
))

route = coordinator.route(ChannelRequest(
    channel="desktop", peer_id="owner", idempotency_key="msg-42",
))
```

## Rules

1. **Surface cannot be widened by an adapter.** A private channel cannot ask to
   become public; a public channel cannot become private.
2. **Session names are stable.** `ChannelSpec.session_for(peer_id)` is the only
   naming rule; adapters do not invent session ids.
3. **Media stays at the boundary.** Adapters may declare media capabilities;
   the core receives normalized text/attachments, not platform-specific blobs.
4. **Layer 3 is policy-heavy.** Public/semi-public actions require rate limits,
   approval where applicable, content provenance and an audit trail.
5. **Layer 1 is safety-first.** Physical actions must pass an independent safety
   gate; the framework does not include a robot driver.
6. **Timestamps cross every boundary.** Every adapter must normalize its clock
   before constructing an event. See [TIMESTAMPS.md](TIMESTAMPS.md).

## Not included

The public package does not ship real social connectors, production credential
stores, Live2D/3D assets, robot drivers, or a hosted gateway. It ships the
contracts and reference implementations needed to build them without leaking a
deployment's private character data.
