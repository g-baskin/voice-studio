---
type: concept
title: "Web static file caching: no-cache revalidation and the service worker"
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
  - "[[entities/server-_AppFiles]]"
  - "[[entities/web-sw-module]]"
  - "[[entities/server-app]]"
sources: []
---

# Web static file caching: no-cache revalidation and the service worker

## Definition

Two caches can hold web files. The server makes the HTTP cache revalidate every file, and the service worker is network first with a versioned offline shell.

| Layer | Behaviour | Evidence |
|---|---|---|
| HTTP | [[entities/server-_AppFiles]] adds `Cache-Control: no-cache`; ETag gives 304 when unchanged | `server.py:246-256`; `tests/test_brand.py:57-62` |
| Service worker | [[entities/web-sw-module]] caches `SHELL` under `naturalvoice-v5`, deletes older `naturalvoice-*` caches, network first, skips `/api/` and non-GET | `sw.js:2-17`, `20-37` |

## Why it matters

- Without revalidation a browser could combine an old `app.css` with new page markup and break the layout.
- Adding a file the offline shell needs means adding it to `SHELL` and bumping the cache name; `tests/test_brand.py:42` checks every listed file exists.
