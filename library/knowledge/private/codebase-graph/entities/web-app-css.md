---
type: entity
title: "web/app.css (design system)"
entity_type: module
status: seed
created: 2026-10-19
updated: 2026-10-19
path: "src/naturalvoice/web/app.css"
language: css
source_extension: ".css"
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
  - "[[entities/web-shell-module]]"
sources: []
---

# web/app.css (design system)

> [!note] Rewritten by the uncommitted desktop UI redesign; colour values may still change. `DESIGN.md` at the repo root is the visual reference.

## Overview

Shared stylesheet for Clean, Studio, Voice Lab and Sample collections: dark first with a matching light theme; page-specific layout stays in each page (`src/naturalvoice/web/app.css:1-3`).

## Behavior

- Tokens on `:root` by role: surfaces (incl. `--control` borders), text, accent, state, radius, layout widths, shadows, focus ring, fonts (`app.css:6-27`).
- Light values under `:root[data-theme="light"]` (`:28-40`) and, when no theme is set, under `prefers-color-scheme: light` (`:41-55`). See [[concepts/web-theming-flow]].
- Sidebar shell: `.shell`, `.sidebar`, `.appnav`, `.sidebar-foot`, `.localchip` (`:84-101`); theme button icons (`:103-114`); `.workspace` (`:115`).
- Segmented tabs for `role="tablist"` (`:174-181`).
- Under 900 px the sidebar becomes a top bar (`:236-245`); reduced motion disables transitions (`:249`).

## Connections

- **used_by:** [[entities/web-index-html]] (`index.html:13`) and the other three pages
- **related:** [[entities/web-shell-module]]

## Sources

- `src/naturalvoice/web/app.css` (lines 1-55, 84-115, 174-181, 236-249)
