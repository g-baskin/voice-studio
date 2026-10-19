---
type: entity
title: "speech_tags module (tag catalog and parser)"
entity_type: module
status: developing
created: 2026-10-19
updated: 2026-10-19
last_commit_hash: "uncommitted (feature/speech-tag-library working tree)"
path: "src/naturalvoice/speech_tags.py"
language: py
depends_on: []
used_by:
  - "[[entities/studio-module]]"
  - "[[entities/tags_api-module]]"
  - "[[entities/tts-module]]"
tested_by:
  - "tests/test_speech_tags.py"
  - "tests/test_asr.py"
tags:
  - entity
  - voices
related:
  - "[[concepts/speech-tag-syntax]]"
  - "[[entities/tag_sounds-module]]"
sources:
  - "src/naturalvoice/speech_tags.py"
---

# speech_tags module (tag catalog and parser)

## Overview

Catalog of 56 **speech tags** with 193 accepted spellings, and the parser that turns tagged script text into
render segments (`src/naturalvoice/speech_tags.py`). Syntax: [[concepts/speech-tag-syntax]].

## Exports (selected)

- `catalog(voice_id, clone_tokens)` tags with `available`/`how` per voice (`speech_tags.py:597`)
- `parse_tagged(text, voice_kind, clone_tags)` -> `(segments, warnings)` (`:663`)
- `resolve`, `normalise` alias lookup (`:560-564`); `voice_kind` (`:569`); `support` (`:573`)
- `combine` stacked delivery styles (`:633`); `strip_tags` for cloud engines (`:778`)
- `CLONE_TOKENS` the 9 native Chatterbox sounds (`:32`); `CATALOG_VERSION = 2` (`:20`)

## Connections

- **used_by:** [[entities/studio-module]] render path, [[entities/tags_api-module]], [[entities/tts-module]] (`tts.py:125-128`)
- **sounds for stock/custom voices:** [[entities/tag_sounds-module]] via [[concepts/clone-assist-sounds]]
- **narrative doc:** `library/knowledge/private/voices/speech-tags.md`
