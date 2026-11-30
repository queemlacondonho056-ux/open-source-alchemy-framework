# License Review

## 1. Selected license

The project has selected:

```text
Apache License 2.0
```

The full standard text is in [`LICENSE`](LICENSE).

No modified or abbreviated license text is used.

## 2. Scope of the license

Apache-2.0 applies to the original code and documentation in this repository, including:

```text
oaf/
protocols/
templates/
examples/
tests/
docs/
README.md
```

Third-party assets are not included and are not automatically covered by Apache-2.0.

## 3. Copyright owner

The final copyright owner name and copyright year are not yet confirmed.

Current handling:

- `LICENSE` contains the standard Apache-2.0 text;
- the appendix retains the standard placeholders;
- no real name, organization, character name or invented year is inserted;
- the owner must confirm the copyright notice before public release.

The owner must not use a private character name as the copyright holder.

## 4. Third-party code

Runtime dependencies:

```text
none
```

The code uses only the Python standard library.

Build dependency:

```text
setuptools>=68
```

Setuptools is not bundled as source and is used only for packaging. Its own license must be observed when building a distribution.

No third-party runtime source code is copied into this repository.

## 5. Third-party assets

No third-party art, voice, Live2D model, texture, motion, expression, audio, video, font, icon or dataset is included.

Live2D assets are explicitly excluded:

- no model files;
- no textures;
- no motions;
- no expressions;
- no physics parameters;
- no voice model;
- no audio;
- no complete desktop-pet implementation.

The included SVG diagram and JSON schemas were authored for this project.

## 6. NOTICE

No third-party NOTICE content is currently required because no third-party source or asset is bundled.

A separate `NOTICE` file is therefore not created at this stage. If a future dependency or asset requires attribution, a NOTICE file must be added before distribution.

## 7. Commercial use

Apache-2.0 permits commercial use, closed-source integration, and commercial SaaS use.

The README may express a preference for open collaboration, but it must not claim that such a preference changes the license. If the owner later wants to prohibit commercial or closed-source use, the license must be reconsidered; README wording alone cannot impose that restriction.

## 8. Distribution boundary

Before public release:

- confirm copyright owner;
- confirm copyright year;
- add the selected copyright notice;
- verify that `LICENSE` is the complete standard text;
- confirm no third-party assets are bundled;
- run the final secret/privacy scan;
- retain this review with the release record.

## 9. No legal advice

This review records the project's licensing state. It is not legal advice.
