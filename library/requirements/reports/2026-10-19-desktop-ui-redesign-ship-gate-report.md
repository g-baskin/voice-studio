---
title: Desktop UI redesign: Ship Gate report
date: 2026-10-19
base_commit: 63d7a43477a41aa33c0d02f362bee8ad77f54a86
branch: feature/desktop-ui-redesign
status: gates passed; awaiting owner approval before any commit or merge
---

# Desktop UI redesign: Ship Gate report

Scope: the desktop UI redesign described in
[PRD-002](../in-work/prd-002-desktop-ui-redesign/prd-002-desktop-ui-redesign-index.md), plus the
documentation, Library, wiki and code graph refresh that describes it. Work is uncommitted on
`feature/desktop-ui-redesign` on top of `dev` at `63d7a43`.

## What changed

| Area | Files | Owner |
|---|---|---|
| Design system, shell, pages | `src/naturalvoice/web/{app.css,shell.js,index.html,studio.html,voicelab.html,samples.html,sw.js}` | orchestrator (round 1), impeccable-wasp-drone (polish) |
| Design context | `PRODUCT.md`, `DESIGN.md` | impeccable-wasp-drone |
| Static file caching | `src/naturalvoice/server.py` (`_AppFiles`), `tests/test_brand.py` | orchestrator |
| Backwards PRD | `library/requirements/in-work/prd-002-desktop-ui-redesign/` | library-wasp-drone |
| Narrative knowledge | `library/knowledge/private/architecture/{web-ui-architecture,system-overview}.md` | knowledge-wasp-drone |
| Wiki entities and concepts | `library/knowledge/private/codebase-graph/{entities,concepts}/`, its README | wiki-wasp-drone |
| User docs | `README.md`, `docs/{studio,clean,voicelab,sample-collections}.md` | technical-writing-craft-wasp-drone |
| Changelog | `CHANGELOG.md` (Unreleased) | changelog-release-notes-wasp-drone |
| Code graph | `library/knowledge/private/codebase-graph/meta/code-graph.{json,md}` | orchestrator (`scripts/code_graph.py --write`) |

No element IDs changed. No dependency files changed (`package.json`, `package-lock.json`,
`pyproject.toml`, `uv.lock`).

## Gate 1: Security (security-wasp-drone)

Passed. No Critical, High or Medium findings; no code changes. One Low/info note: the inline
theme boot script would need a hash or an external file if a strict Content-Security-Policy is
added later. Report: [qa/security-review.md](../in-work/prd-002-desktop-ui-redesign/qa/security-review.md).

## Gate 2: Quality (quality-wasp-drone)

Passed. AC-1 to AC-11 all met with fresh evidence. Two knowledge pages had stale line references
and a missing `--control` token; fixed. Suggestions: tighten AC-3 wording (the theme switch sits in
the sidebar footer, outside `nav.appnav`) and add an automated theme-switch test.
Report: [qa/quality-review.md](../in-work/prd-002-desktop-ui-redesign/qa/quality-review.md).

## Gate 3: Repository health (orchestrator, github-repo-health-stinger)

Collection mode: local clone only (no `gh` or API calls), scoped to this candidate. Branch
protection, repository settings and remote state were not assessed.

| Check | Result |
|---|---|
| Branching | Feature branch off the integration branch `dev` (per `CLAUDE.md`); original checkout clean on `dev` |
| Base freshness | Local `dev` still at `63d7a43`; remote freshness not checked |
| CI | `.github/workflows/ci.yml` unchanged and still disabled at the owner's request |
| `.gitignore` | Unchanged; all local artefacts (`.venv/`, `node_modules/`, caches) are ignored |
| Untracked files | 12, all intended: `PRODUCT.md`, `DESIGN.md`, `shell.js`, PRD-002 and its QA reports, new knowledge and wiki pages |
| Docs | No absolute local paths in repository Markdown; relative links checked by the docs pass |

## Verification evidence

| Check | Result |
|---|---|
| `npm run check` (ruff, eslint, shellcheck, prettier, shfmt, DOM types, code graph, mypy, tsc) | exit 0 |
| `uv run pytest -q` | 167 passed, 8 skipped |
| Impeccable detector `detect src/naturalvoice/web/` | exit 0, 0 findings (17 before polish, no waivers) |
| Browser: studio, voicelab, stars | passed (after the final changes) |
| Browser: workflow, templates, samples | passed earlier in this round; not re-run after the colour polish |
| Browser: clone | not run (needs the cloning engine and a reference recording) |

## Known pre-existing issue (not changed)

`library/knowledge/private/architecture/system-overview.md` links to `../data/storage-layout.md`,
which has never existed in git. The previous Ship Gate report lists it as present.

## Next step

Owner review of the diff and these reports, then explicit approval to commit on the feature branch
and, separately, to merge into `dev`.
