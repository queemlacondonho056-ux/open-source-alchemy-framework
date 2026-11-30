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
