---
type: entity
title: "server._AppFiles (no-cache static mount)"
entity_type: class
status: developing
created: 2026-10-19
updated: 2026-10-19
path: "src/naturalvoice/server.py"
language: python
source_extension: ".py"
depends_on: []
used_by:
  - "[[entities/server-app]]"
tested_by:
  - "tests/test_brand.py"
last_commit_hash: "63d7a43477a41aa33c0d02f362bee8ad77f54a86"
tags:
  - entity
  - web
related:
  - "[[concepts/web-static-file-caching]]"
sources: []
---

# server._AppFiles (no-cache static mount)

> [!note] Uncommitted at scan time: added by the desktop UI redesign on top of `63d7a43`.

## Overview

`StaticFiles` subclass that serves the web app with `Cache-Control: no-cache`, so browsers revalidate each file by ETag instead of reusing a stale copy (`src/naturalvoice/server.py:246-253`).

## Signature / Definition

```python
class _AppFiles(StaticFiles):
    def file_response(self, *args, **kwargs): ...
```

## Behavior

- Calls the parent `file_response` and sets the `Cache-Control` header (`server.py:250-253`).
- Mounted at `/` with `html=True`, after all routers (`server.py:256`).

## Connections

- **used_by:** [[entities/server-app]] (`server.py:256`)
- **related concepts:** [[concepts/web-static-file-caching]]

## Tested by

- `tests/test_brand.py:57-62`: header is `no-cache` and `If-None-Match` returns 304 for `studio.html`, `app.css`, `shell.js`.

## Sources

- `src/naturalvoice/server.py` (lines 246-256)
