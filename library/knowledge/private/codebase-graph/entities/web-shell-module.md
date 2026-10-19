---
type: entity
title: "web/shell.js (sidebar theme switch)"
entity_type: module
status: developing
created: 2026-10-19
updated: 2026-10-19
path: "src/naturalvoice/web/shell.js"
language: js
depends_on: []
used_by:
  - "[[entities/web-index-html]]"
tested_by: []
last_commit_hash: "63d7a43477a41aa33c0d02f362bee8ad77f54a86"
tags:
  - entity
  - web
related:
  - "[[concepts/web-theming-flow]]"
  - "[[entities/web-app-css]]"
  - "[[entities/web-sw-module]]"
sources: []
---

# web/shell.js (sidebar theme switch)

> [!note] Uncommitted at scan time: added by the desktop UI redesign on top of `63d7a43`.

## Overview

App shell script loaded by all four pages before their page script (for example `src/naturalvoice/web/samples.html:126`). It wires every `[data-theme-toggle]` button in the sidebar (`shell.js:8`).

## Behavior

- Storage key: `voicestudio-theme` (`shell.js:4`).
- Current theme is `html[data-theme]`, or the system `prefers-color-scheme` when unset (`shell.js:6`).
- Sets the button label to the theme it switches to and a matching `aria-label` (`shell.js:7`, `9-11`).
- On click, flips `data-theme` and saves it; a storage error is ignored so the switch still works for the page (`shell.js:12-20`).
- Applying a saved choice before first paint is not done here but by each page's inline `<script data-theme-boot>` (`index.html:12`); see [[concepts/web-theming-flow]].

## Connections

- **used_by:** [[entities/web-index-html]] (`index.html:187`); also `studio.html:314`, `voicelab.html:176`, `samples.html:126` (no entity pages)
- **related:** [[entities/web-app-css]] (styles `.themebtn`), [[entities/web-sw-module]] (caches this file)

## Tested by

- `tests/test_brand.py:57` (served with `Cache-Control: no-cache`); no behaviour test of the switch found.

## Sources

- `src/naturalvoice/web/shell.js` (lines 1-23)
