---
type: entity
title: "tags_api router (/api/tags)"
entity_type: endpoint
status: developing
created: 2026-10-19
updated: 2026-10-19
last_commit_hash: "uncommitted (feature/speech-tag-library working tree)"
path: "src/naturalvoice/tags_api.py"
language: py
depends_on:
  - "[[entities/speech_tags-module]]"
  - "[[entities/studio-module]]"
used_by:
  - "[[entities/server-app]]"
  - "[[entities/web-studio-module]]"
tested_by:
  - "tests/test_tags_api.py"
  - "tests/browser_tags.cjs"
tags:
  - entity
  - api
related:
  - "[[concepts/speech-tag-syntax]]"
sources:
  - "src/naturalvoice/tags_api.py"
---

# tags_api router (/api/tags)

## Overview

FastAPI router mounted at `/api/tags` with the `local_request` dependency (loopback and same-origin) (`src/naturalvoice/tags_api.py:13`).

## Routes

- `GET /api/tags?voice=<id>` returns `speech_tags.catalog()` for that voice: syntax help plus tags with `available`/`how` (`tags_api.py:28-29`).
- `POST /api/tags/preview` `{voice, tag, text?}` renders the tag's example (or `text`) through the Studio line renderer and returns WAV (`:40-41`).

## Connections

- **depends_on:** [[entities/speech_tags-module]], [[entities/studio-module]]
- **mounted by:** [[entities/server-app]]; **used by:** Studio Tags picker ([[entities/web-studio-module]]) and the Voice Lab Tags tab
