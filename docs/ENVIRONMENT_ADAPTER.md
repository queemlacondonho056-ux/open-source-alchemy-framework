# Environment Adapter

## 1. Contract

```python
class BaseEnvironmentAdapter:
    adapter_id: str
    capabilities: tuple[str, ...]
    def start(self, core=None): ...
    def stop(self): ...
    def send(self, intent): ...
    def receive(self, event): ...
    def health(self): ...
```

The adapter translates between a carrier and the public protocol. It owns permissions, delivery and carrier-specific errors.

## 2. Custom adapter

See:

```text
examples/custom_environment/
```

It demonstrates:

- text event ingestion;
- expression delivery;
- action request and feedback;
- speech intent;
- playback event;
- viseme event;
- connection state;
- capability descriptors.

## 3. Desktop pet

`DesktopPetAdapter` is a carrier-neutral specialization. A concrete Live2D or Godot adapter maps opaque expression/action/viseme ids to its own renderer.

The repository includes no Live2D model, texture, motion, expression, audio, TTS model or complete desktop pet.

## 4. Capabilities

Declare only what the carrier supports:

```text
text
expression
action
speech
audio_playback
viseme
status
reconnect
```

Unsupported requests must be rejected, not silently treated as successful.

## 5. Future carriers

Place a new carrier in exactly one environment layer:

| Carrier | Layer | Required extra control |
| --- | --- | --- |
| robot / actuator / sensor | embodied | independent safety gate and command approval |
| desktop pet / local chat / voice / video | virtual-direct | capability declaration, media boundary, user consent |
| public or semi-public platform | social | rate limits, approval, provenance, audit |

Before implementing a carrier, register a `ChannelSpec` with the
`ChannelCoordinator` and normalize imported timestamps with `oaf.time`:

```python
from oaf import ChannelSpec, EnvironmentLayer, normalize_timestamp

spec = ChannelSpec(
    channel_id="my-carrier",
    layer=EnvironmentLayer.VIRTUAL_DIRECT,
    session_prefix="my-carrier",
    capabilities=("text_in", "text_out", "expression"),
    media=("image",),
)
event_timestamp = normalize_timestamp(raw_platform_time)
```

The adapter translates the carrier; it does not build personality, memory or
prompts. See [ENVIRONMENT_LAYERS.md](ENVIRONMENT_LAYERS.md) and
[TIMESTAMPS.md](TIMESTAMPS.md).

- CLI
- Web
- Live2D
- Godot 3D
- QQ / WeChat message adapters
- ROS2 embodied systems

Only the CLI, local and mock examples are implemented. Physical control requires a separate safety layer; the LLM must not directly drive actuators.
