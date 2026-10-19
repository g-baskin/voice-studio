---
type: concept
title: "Speech tag syntax"
complexity: intermediate
domain: voices
aliases: []
created: 2026-10-19
updated: 2026-10-19
status: developing
tags:
  - concept
  - voices
related:
  - "[[entities/speech_tags-module]]"
  - "[[entities/tags_api-module]]"
  - "[[concepts/clone-assist-sounds]]"
sources:
  - "src/naturalvoice/speech_tags.py"
---

# Speech tag syntax

## Definition

A **speech tag** (CONTEXT.md) is a square-bracket instruction in script text that is performed or removed with a warning, never read aloud. Parsed by [[entities/speech_tags-module]].

## How it works

- Case-insensitive, whitespace-normalised; aliases resolve to one canonical id (`speech_tags.py:560-564`).
- **Point** tags (sounds, hesitations, timing, `[pause 1.5s]`, `[break]`) act where they sit.
- **Span** (delivery) tags last to the sentence end, `[/tag]`, or `[normal]`; they stack via `combine` (`:633`).
- **Next-word** tags (`[emphasis]`, `[stammer]`, `[drawn out]`) change one word.
- Unknown or unavailable tags are dropped with a warning; cloud engines get `strip_tags` output.

## Related

- Sounds on stock/custom voices: [[concepts/clone-assist-sounds]]
- Availability per voice: [[entities/tags_api-module]]
- Voice kinds: [[concepts/voices-voice-categories]]
