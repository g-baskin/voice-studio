---
type: entity
title: "web/index.html (Clean page shell)"
entity_type: module
status: seed
created: 2026-10-19
updated: 2026-10-19
path: "src/naturalvoice/web/index.html"
language: unknown
source_extension: ".html"
depends_on:
  - "[[entities/web-workflow-module]]"
  - "[[entities/web-shell-module]]"
  - "[[entities/web-app-css]]"
used_by:
  - "[[entities/server-app]]"
last_commit_hash: "63d7a43477a41aa33c0d02f362bee8ad77f54a86"
tested_by: []
tags:
  - entity
  - cleanup
related:
  - "[[concepts/cleanup-processing-pipeline]]"
  - "[[concepts/web-theming-flow]]"
sources: []
---

# web/index.html (Clean page shell)

## Overview

Static HTML page titled "Voice Studio" (`src/naturalvoice/web/index.html:6`) with the heading "Clean" (`index.html:71`), served from the `web` directory by the server's static mount (`src/naturalvoice/server.py:23`, `server.py:256`). It hosts the "Fix a voice" and "Text to voice" tabs (`index.html:75-77`). Since the uncommitted desktop UI redesign it uses the shared sidebar shell instead of a top header.

## Behavior

- Links the web manifest and icons (`index.html:7-11`), applies a saved theme with an inline `<script data-theme-boot>` (`:12`; see [[concepts/web-theming-flow]]) and links [[entities/web-app-css]] (`:13`).
- Loads [[entities/web-shell-module]] (`index.html:187`) and registers the service worker (`:349`).
- Inline script (`index.html:189` onward) defines cleanup slider labels and templates, and fetches `api/presets` (`:286`), `api/voices` (`:306`) and posts to `api/speak` (`:340`).
- Loads `workflow.js` last (`index.html:351`).

## Connections

- **depends_on:** [[entities/web-workflow-module]] (`index.html:351`), [[entities/web-shell-module]] (`:187`), [[entities/web-app-css]] (`:13`), [[entities/server-route-api-speak]] (`index.html:340`)
- **used_by:** [[entities/server-app]] (`server.py:256`)
- **related concepts:** [[concepts/cleanup-processing-pipeline]]

## Sources

- `src/naturalvoice/web/index.html` (lines 6-13, 71, 75-77, 187, 189, 286, 306, 340, 349, 351)
- `src/naturalvoice/server.py` (lines 23, 256)
