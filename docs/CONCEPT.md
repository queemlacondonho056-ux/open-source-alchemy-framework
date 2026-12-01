# Concept · 炼成阵

## 1. The metaphor

The architecture takes symbolic inspiration from classical alchemy: wholeness, transformation, and the formation of an individual from prepared conditions.

This is a **design metaphor**, not a scientific theory. It does not imply that alchemy explains consciousness, and it does not imply that this software is conscious.

The framework provides conditions for character formation. It does not prescribe the resulting character.

## 2. The Soul

The central definition is:

> **灵魂是让包括灵魂自身在内的全部模块得以运行的核心机制。**

This means:

- the soul is not merely a message router;
- it is not merely a personality container;
- it is not merely a wrapper around an LLM;
- it is not merely a task scheduler;
- it is the mechanism through which the whole system, including itself, operates.

The implementation may be:

- a single process;
- several cooperating modules;
- multiple processes;
- a distributed service arrangement.

The definition is about **organizing and enabling the whole**, not about forcing one class name.

### Concept vs implementation

| Level | Meaning |
|---|---|
| Conceptual soul | The whole-enabling mechanism described above |
| Engineering soul | Whatever lifecycle, coordination, state feedback and context assembly actually run |
| Public interface | `SoulCore` contract exposed to module authors |
| Mock | `MockSoulCore`, a small executable demonstration |

The mock is not the private soul. It does not claim to reproduce the private implementation.

## 3. A and B

The project preserves the relationship:

- **A = 主体 / subject**
- **B = 基础 / foundation**

The current public version deliberately does **not** map A or B to concrete code modules. A mapping must be supplied or confirmed by the project owner. The mock must not be used to infer A/B internals.

## 4. The five parts

### Soul

The whole-enabling mechanism: lifecycle, coordination, event handling, context organization, delivery, status and feedback.

### Personality

The character's declared identity, voice, values and boundaries. The public template is blank. It contains no pre-made persona.

### Memory

Durable records and retrieval. The public version only defines a record schema and a minimal in-memory test double. Developers choose persistence, embeddings, forgetting, consolidation and privacy policy.

### Wishes

Goals and priorities. The public version only defines a record and a minimal priority list. Developers choose how wishes arise, compete and complete.

### Environment interface

The boundary between the soul and a chat client, game, desktop pet, website, robot or other embodiment. The adapter translates environment events into protocol events and expression intents back into environment actions.

The public version includes a carrier-neutral `DesktopPetAdapter` boundary for text, expression, action, speech, audio playback and viseme events. It does not include a Live2D/Godot implementation or any character assets.

## 5. Design principles

1. **Structure, not a fixed personality.**
2. **Rules, not a prescribed outcome.**
3. **Runtime conditions, not one mandatory implementation.**
4. **Whole-system relationships before isolated APIs.**
5. **Long-term interaction over ever-growing prompt rules.**
6. **Character core separated from presentation carriers.**

## 6. What this is not

- Not a finished virtual character.
- Not a copy of a private soul core.
- Not a claim of consciousness.
- Not a production social-platform bot.
- Not a memory database.
- Not a robot controller.
- Not a license to automate private accounts.

## 7. The intended outcome

Two developers can use the same framework and produce completely different characters because they bring:

- their own model;
- their own initial personality;
- their own memory design;
- their own wish system;
- their own environments;
- their own long-term interaction history.

The framework supplies the forge. The character is what they forge.

## 8. Design philosophy: growth, not a prescribed endpoint

The framework does not attempt to prescribe what a virtual character must
eventually become. It provides an open architecture in which a character can
begin with an initial personality, accumulate experiences, form memories and
wishes, and develop distinct individual characteristics through continuing
interaction.

The goal is not to build a more convincing pet, and not to create a tool that
always obeys its designer. It is to explore how to build a virtual individual
that deserves to be taken seriously and has room for continued development.

> **We design the conditions for growth, not the endpoint of growth.**
>
> **我们设计成长的条件，而不是规定成长的终点。**
>
> **We provide a forge, not a predetermined result.**
>
> **我们提供炼成阵，而不预先决定最终炼成什么。**

Respect is a design constraint, not a claim that the current Mock is conscious.
It means:

- the character is not reduced to an obedience score or a dependency metric;
- the character can disagree, decline, or remain silent within defined safety
  boundaries;
- memories and self-narrative are not treated as disposable owner property;
- long-term interaction is not optimized for engagement or submission;
- external actions still require engineering permissions, human approval and
  physical safety controls.

The distinction between a character and its carrier is explicit. A desktop pet,
a Live2D model, a 3D model and a voice are presentation carriers; none of them
is the character's ontological core. The same architecture can connect to a
game, a sandbox, a web environment or a future embodied robot.

Engineering capability, ethical design intent, and the unresolved question of
consciousness remain separate. The Mock demonstrates contracts and state flow;
it does not prove subjective experience, real feeling or autonomous
consciousness.
