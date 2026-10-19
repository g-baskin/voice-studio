---
type: concept
title: "Web theming flow: system, saved choice, first paint"
complexity: basic
domain: web
aliases: []
created: 2026-10-19
updated: 2026-10-19
status: developing
tags:
  - concept
  - web
related:
  - "[[entities/web-shell-module]]"
  - "[[entities/web-app-css]]"
  - "[[entities/web-index-html]]"
sources: []
---

# Web theming flow: system, saved choice, first paint

## Definition

The theme is dark by default, follows the system light setting when the user has not chosen, and uses the saved choice when there is one. Narrative: `library/knowledge/private/architecture/web-ui-architecture.md`.

## Steps

| Step | Where | Evidence |
|---|---|---|
| Inline `<script data-theme-boot>` in `<head>` reads `voicestudio-theme` and sets `html[data-theme]` to `light` or `dark` before the stylesheet loads | each page | `index.html:12-13`, `samples.html:9-10` |
| Tokens switch on `data-theme`, or on `prefers-color-scheme` when unset | [[entities/web-app-css]] | `app.css:28-55` |
| Sidebar switch flips and saves the theme | [[entities/web-shell-module]] | `shell.js:12-20` |

## Why it matters

- Applying the saved theme in `<head>` avoids a flash of the wrong theme on load.
- Light token values exist twice in `app.css`; change both blocks together.
- Once saved, the choice overrides the system setting in that browser; there is no "follow system" option.
