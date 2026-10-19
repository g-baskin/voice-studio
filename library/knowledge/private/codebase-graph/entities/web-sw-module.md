---
type: entity
title: "web/sw.js (service worker)"
entity_type: module
status: developing
created: 2026-10-19
updated: 2026-10-19
path: "src/naturalvoice/web/sw.js"
language: js
depends_on: []
used_by: []
tested_by: []
last_commit_hash: "63d7a43477a41aa33c0d02f362bee8ad77f54a86"
tags:
  - entity
  - cleanup
related:
  - "[[concepts/cleanup-processing-pipeline]]"
  - "[[concepts/web-static-file-caching]]"
  - "[[entities/web-shell-module]]"
sources: []
---

# web/sw.js (service worker)

## Overview

Minimal service worker caching the app shell so the page installs as an app (`src/naturalvoice/web/sw.js:1`).

## Signature / Definition

```js
const CACHE = 'naturalvoice-v5'
const SHELL = ['./', 'index.html', 'workflow.js', 'shell.js', 'app.css', ...]
```

## Behavior

- Install caches `SHELL` (`sw.js:2-19`); activate deletes older `naturalvoice-*` caches (`:20-30`).
- Fetch: never intercepts non-GET or `/api/` requests; otherwise network first, cache fallback (`:31-37`).
- Registered by the Clean page (`src/naturalvoice/web/index.html:349`).
- Desktop UI redesign (uncommitted on `63d7a43`): cache renamed from `naturalvoice-v4` to `naturalvoice-v5` and [[entities/web-shell-module]] added to `SHELL`. See [[concepts/web-static-file-caching]].

## Connections

- **depends_on:** none in chunk
- **used_by:** none found
- **related concepts:** [[concepts/cleanup-processing-pipeline]], [[concepts/cleanup-job-lifecycle]], [[concepts/web-static-file-caching]]

## Tested by

- `tests/test_brand.py:52-54` (every `SHELL` file exists)

## History

- **Scan HEAD:** commit `0a207b3` (`dev`), 2026-10-18. Per-symbol git history not traced in this partial scan.

## Sources

- `src/naturalvoice/web/sw.js` (lines 1-37)
