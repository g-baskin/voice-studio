# PRD-002: Desktop UI redesign *(Retroactive)*

> **Status:** In work (implementation uncommitted; visual polish continuing)
> **Priority:** - *(retroactive - most of the work is done)*
> **Written:** October 2026
> **Retroactive:** Yes - this PRD was written after implementation, from the uncommitted working tree on top of commit `63d7a43477a41aa33c0d02f362bee8ad77f54a86` (`dev`). Line numbers below refer to that working tree and may shift while polishing continues.
> **Schema changes:** None (no API, storage or data changes)

---

## What was built

A shared desktop design system and app shell for all four pages: Clean (`src/naturalvoice/web/index.html`), Studio (`studio.html`), Voice Lab (`voicelab.html`) and Sample collections (`samples.html`). The work is presentation only: element IDs and page behaviour are unchanged.

- **Design system.** `src/naturalvoice/web/app.css` is rewritten around tokens for surfaces, text, accent, state, radius and shadow (`app.css:6-27`). The default is dark first, a warm graphite with a soft amber accent, with a matching light theme (`app.css:1-3`, `28-40`). The product and visual rules are described in `PRODUCT.md` and `DESIGN.md` at the repo root (added by the UI worker; exact colour values may still change).
- **Theme.** With no saved choice the theme follows the operating system through `prefers-color-scheme` (`app.css:41-55`). A sidebar switch in the new `src/naturalvoice/web/shell.js` sets `html[data-theme]` and saves the choice in `localStorage` under `voicestudio-theme` (`shell.js:4`, `12-18`). Each page applies a saved choice before first paint with an inline `<script data-theme-boot>` in `<head>` (for example `index.html:12`).
- **Sidebar shell.** Every page uses a left sidebar (`.shell`, `.sidebar`, `app.css:84-101`) with the brand, two navigation groups (Create: Studio, Clean; Voices: Voice Lab, Sample collections), the theme switch and a "Running on this computer" indicator (`samples.html:41-56`). Under 900 px wide it collapses to a top bar (`app.css:236-245`). The old top header and navigation are removed. Voice Lab's separate "Voice sample collections" link is removed because the sidebar has it. The Clean page heading is now "Clean" (`index.html:71`; previously "Voice Studio").
- **Studio layout.** At 1240 px and wider, Studio uses two columns: the script on the left and Export plus Render in a sticky right panel, `aside.studio-side` (`studio.html:19-26`, `221`).
- **Voice Lab.** Segmented tabs (`.tabs`, `app.css:174-181`), highlighted rows on hover and in-list actions that stay quiet until the row is hovered or focused (`voicelab.html:24-29`).
- **Caching.** The service worker cache is renamed `naturalvoice-v5` and `shell.js` is added to the offline shell (`sw.js:2`, `7`). The server now serves web files with `Cache-Control: no-cache` through `_AppFiles` (`src/naturalvoice/server.py:246-256`), so browsers revalidate each file by ETag and never combine a stale `app.css` with new markup.

## Goals

- One consistent, calm desktop look across all pages, with dark and light themes.
- Navigation that shows every workspace in one place on every page.
- No change to behaviour, element IDs, APIs or dependencies, so existing scripts and tests keep working.
- After an update, browsers never show new markup with old CSS.

## Non-goals (NOT built)

- No new features, API routes, storage or settings beyond the theme choice.
- No new runtime or development dependencies (no CSS framework, font or icon package; icons are inline SVG).
- No mobile-specific redesign beyond the under-900 px top bar.
- No change to the theme choice outside the browser: it is stored per browser, not in the app's data folder.

## Source workflow and evidence

**Source identity:** `voice-studio` working tree on `feature/desktop-ui-redesign`, base `63d7a43`.
**Template origin:** library-stinger `templates/prd-template.md`, following the shape of PRD-001.
**Maintenance owner and review triggers:** repo owner; changes to `src/naturalvoice/web/app.css`, `shell.js`, the page shells, `sw.js` or `_AppFiles` in `server.py`.

| Claim | Status | Locator | Verification owner |
|---|---|---|---|
| Behaviour described in this PRD | SOURCE_OBSERVED | file:line citations throughout | library-wasp-drone |
| Element IDs unchanged on all four pages | SOURCE_OBSERVED (sorted `id="..."` lists equal to `HEAD`) | `git diff` of the four pages | library-wasp-drone |
| No-cache header test passes | NOT_RUN (by this drone) | `tests/test_brand.py:57` | quality-wasp-drone |
| Impeccable detector gate | NOT_RUN; the detector is not in this repo and is run by the UI worker | UI worker's report | UI worker / owner |
| Browser suites | NOT_RUN | `tests/browser_*.cjs` | quality-wasp-drone |

## Acceptance criteria

| ID | Criterion | How to test |
|---|---|---|
| AC-1 | With no saved choice, the theme follows the system light or dark setting. | Clear `localStorage`, emulate `prefers-color-scheme: light` and `dark`; the page colours switch and `html` has no `data-theme`. |
| AC-2 | The sidebar switch changes the theme, saves it under `voicestudio-theme`, and the saved theme is applied before first paint on every page. | Click the switch, reload each of the four pages; `html[data-theme]` matches the saved value and each page's `<head>` contains `<script data-theme-boot>` before `app.css`. |
| AC-3 | All four pages show the same sidebar with Create (Studio, Clean) and Voices (Voice Lab, Sample collections), the current page marked with `aria-current="page"`, the theme switch and "Running on this computer". | Open each page; inspect `nav.appnav`. |
| AC-4 | Under 900 px the sidebar becomes a top bar and no content is hidden or overflows horizontally. | Resize to 899 px and 390 px on each page. |
| AC-5 | Studio shows script and a sticky `aside.studio-side` with Export and Render side by side at 1240 px and wider, and one column below. | Resize Studio across 1240 px. |
| AC-6 | Element IDs are unchanged on every page. | Compare sorted `id` attributes with the base commit; `uv run python scripts/web_types.py` reports no drift. |
| AC-7 | No new dependencies. | `pyproject.toml`, `uv.lock`, `package.json` and `package-lock.json` are unchanged by this work. |
| AC-8 | The Impeccable detector gate reports no findings. | Run by the UI worker; result recorded in the QA report. |
| AC-9 | Static web files are served with `Cache-Control: no-cache` and answer `If-None-Match` with 304. | `tests/test_brand.py::test_web_files_are_revalidated_so_updates_never_mix_old_and_new_assets` |
| AC-10 | The service worker uses cache `naturalvoice-v5` and caches `shell.js`. | `sw.js:2`, `7`; `tests/test_brand.py::test_manifest_icons_and_page_links_resolve_over_http` checks every cached file exists. |
| AC-11 | Existing checks and suites pass. | `npm run check`, `uv run pytest`, and the `tests/browser_*.cjs` scripts (see `AGENTS.md` for setup). |

## Definition of Done checklist

- None; no project Definition of Done. Move this folder to `completed/` once the UI work is committed and AC-1 to AC-11 are verified.

## API changes

- None. The only server change is the response header on static files.

## Contract dependencies

- None; no shared boundary identified.

## Open questions

- [ ] Final colour values may change while the UI worker polishes; `DESIGN.md` is the reference.
- [ ] QA report not yet written (owned by quality-wasp-drone; target `qa/prd-002-desktop-ui-redesign-qa.md`).

## Related

- Architecture: [`web-ui-architecture.md`](../../../knowledge/private/architecture/web-ui-architecture.md), [`system-overview.md`](../../../knowledge/private/architecture/system-overview.md)
- User docs: [`docs/studio.md`](../../../../docs/studio.md), [`docs/clean.md`](../../../../docs/clean.md), [`docs/voicelab.md`](../../../../docs/voicelab.md), [`docs/sample-collections.md`](../../../../docs/sample-collections.md)
- Previous PRD: [`prd-001`](../../completed/prd-001-voice-sample-collections/prd-001-voice-sample-collections-index.md)
