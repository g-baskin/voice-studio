---
type: concept
title: "Clone-assist sounds"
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
  - "[[entities/tag_sounds-module]]"
  - "[[entities/clone-module]]"
  - "[[concepts/speech-tag-syntax]]"
sources:
  - "src/naturalvoice/speech_tags.py"
---

# Clone-assist sounds

## Definition

**Clone-assist** (CONTEXT.md) performs a non-verbal sound for a stock or custom voice by giving the cloning engine a private Kokoro reference of that voice. The reference is cached and is never a cloned voice in the library.

## How it works

1. [[entities/tag_sounds-module]] `stock_sound` checks `<DATA_DIR>/cache/tag_sounds/sounds/` (`tag_sounds.py:321`).
2. If missing, it speaks a fixed reference text with Kokoro and prepares it with `clone.prepare_reference` into `refs/` (`:271-289`).
3. The Chatterbox worker speaks `"[tag] Okay."`; `cut_before_word` keeps the sound (`:28`, `:292`).
4. The sound is level-matched to the voice and saved atomically.

First use takes about 30-50 s; later uses read the cache.

## Related

- [[entities/clone-module]], [[concepts/voices-isolated-engines]], [[concepts/voices-voice-categories]], [[concepts/speech-tag-syntax]]
