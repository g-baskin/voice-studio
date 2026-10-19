---
type: entity
title: "tag_sounds module (tag DSP and clone-assist sounds)"
entity_type: module
status: developing
created: 2026-10-19
updated: 2026-10-19
last_commit_hash: "uncommitted (feature/speech-tag-library working tree)"
path: "src/naturalvoice/tag_sounds.py"
language: py
depends_on:
  - "[[entities/clone-module]]"
  - "[[entities/tts-module]]"
  - "[[entities/voices-module]]"
used_by:
  - "[[entities/studio-module]]"
tested_by:
  - "tests/test_tag_sounds.py"
tags:
  - entity
  - voices
related:
  - "[[concepts/clone-assist-sounds]]"
  - "[[entities/speech_tags-module]]"
sources:
  - "src/naturalvoice/tag_sounds.py"
---

# tag_sounds module (tag DSP and clone-assist sounds)

## Overview

Signal processing and sound sources behind [[entities/speech_tags-module]] (`src/naturalvoice/tag_sounds.py`).

## Exports (selected)

- `whisperize(x, sr, seed)` LPC noise resynthesis: same length, unvoiced (`tag_sounds.py:99`)
- `synth_breath(kind, sr, seed)` breath, inhale, exhale (`:156`)
- `signature(x, sr)` acoustic measurements for tests: duration, RMS, voiced ratio, flatness, F0, burst rate (`:210`)
- `stock_sound(voice_id, tag_id, seed)` clone-assist sound, cached (`:321`); `cut_before_word` (`:292`); `cache_key` (`:264`)

## Behavior

- Cache under `<DATA_DIR>/cache/tag_sounds/{refs,sounds}` (`:247-251`); key includes `SOUND_VERSION` and the clone engine version.
- Returns `None` when the clone engine is missing, the tag is not a clone event tag, or the cut is shorter than 0.15 s.

## Connections

- **depends_on:** [[entities/clone-module]] (`prepare_reference`, worker `speak`), [[entities/tts-module]] (`speak_kokoro`), [[entities/voices-module]] (`DATA_DIR`)
- **flow:** [[concepts/clone-assist-sounds]]
