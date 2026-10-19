# QA report: prd-002 desktop UI redesign

Plan: `library/requirements/in-work/prd-002-desktop-ui-redesign/prd-002-desktop-ui-redesign-index.md`
Candidate: worktree branch `feature/desktop-ui-redesign`, base `dev` 63d7a43, uncommitted changes (git diff + untracked files), audited 2026-10-18.
Ordering: security review passed first (`qa/security-review.md`). No ordering violation.

## Summary

The implementation meets AC-1 to AC-11. Every check below was run on this audit and passed. The only problems were stale line references and a missing `--control` token in the knowledge docs. They were fixed in place. No code defects were found.

## Scorecard

| Axis | Status |
|---|---|
| Completeness | Pass: AC-1 to AC-11 all traced to code and evidence |
| Correctness | Pass: tests, typecheck, browser scripts and the Playwright probe all pass |
| Alignment | Pass: IDs unchanged, no new dependencies, no API change |
| Gaps | Minor: doc drift (fixed); the theme switch has no automated test |
| Detrimental patterns | None found |

## Critical Issues (must fix)

None.

## Warnings (should fix)

None remaining. Fixed during the audit:
- `library/knowledge/private/architecture/web-ui-architecture.md:33,37` cited `samples.html:127-128` and `samples.html:41-56`. The code is now `<script src="shell.js">` at `samples.html:126` and `</aside>` at `samples.html:55`. Updated to `126-127` and `41-55`.
- `library/knowledge/private/codebase-graph/entities/web-shell-module.md:31,43` cited `samples.html:127`. Updated to `126`.
- The token role lists in `web-ui-architecture.md:56` and `codebase-graph/entities/web-app-css.md:35` left out the new `--control` token (`app.css:10`, `:31`). Added it.

Checked with no drift found: `DESIGN.md` (stone grey light neutrals, `--control`, dark `--faint` #999287 all match `app.css:9-53`), `PRODUCT.md`, `README.md`, `CHANGELOG.md`, `docs/*.md`, `system-overview.md`, and the server/sw/index entity and concept pages (line references match `server.py:246-256`, `sw.js:2-37`, `index.html:12-13,187,349,351`, `shell.js:4-20`).

## Suggestions (consider improving)

- `src/naturalvoice/web/shell.js:12-22`: no automated test covers the theme switch. `web-shell-module.md:48` already notes this. A small browser check would lock in AC-2.
- AC-3 says to "inspect `nav.appnav`". The theme switch and "Running on this computer" are in the same `aside.sidebar` footer (for example `studio.html:85-86`), not inside the `nav`. This meets the intent of the AC. If the wording matters, `library-wasp-drone` should clarify it.

## Plan Item Traceability

| AC | Verdict | Evidence (fresh) |
|---|---|---|
| AC-1 | Pass | Playwright, localStorage cleared: dark context body `rgb(18,17,16)`, light context `rgb(238,237,234)`; `html` has no `data-theme` in either |
| AC-2 | Pass | Clicking `[data-theme-toggle]` saved `voicestudio-theme=light`; reloading all 4 pages gave `html[data-theme=light]`; `<script data-theme-boot>` comes before `app.css` on each page (`index.html:12-13`, `studio.html:12-13`, `voicelab.html:12-13`, `samples.html:9-10`) |
| AC-3 | Pass | Each page has `nav.appnav` with Create (Studio, Clean) and Voices (Voice Lab, Sample collections), and `aria-current="page"` on its own link; switch and chip are in the sidebar footer (see Suggestions) |
| AC-4 | Pass | No horizontal overflow (`scrollWidth <= innerWidth`) at 899, 420 and 390 px on all 4 pages; the top bar comes from `app.css:236-250` |
| AC-5 | Pass | At 1240 px `aside.studio-side` is `position: sticky` beside the script (left 808); at 1239 px it is `static` and stacks below (left 268) |
| AC-6 | Pass | Sorted `id` lists match `git show HEAD:` for index, studio, voicelab and samples; `web_types.py`: "DOM declarations match the HTML templates." |
| AC-7 | Pass | `git diff --stat` on pyproject.toml, uv.lock, package.json and package-lock.json shows no changes |
| AC-8 | Pass | Impeccable `detect src/naturalvoice/web/` exit 0 |
| AC-9 | Pass | `curl -I /app.css`: `cache-control: no-cache` plus ETag; `If-None-Match` returns 304; `test_brand.py:57` passes |
| AC-10 | Pass | `sw.js:2` is `naturalvoice-v5`; `sw.js:7` is `shell.js`; `test_brand.py:42` passes |
| AC-11 | Pass | `npm run check` exit 0; pytest 167 passed, 8 skipped; `browser_studio`, `browser_voicelab` and `browser_stars` pass against :8772 |

Not re-run this audit: the workflow, templates and samples browser scripts. They need servers on 8765/8773 and passed earlier in this goal.

## Files Changed

- `src/naturalvoice/web/app.css`: shared tokens (dark plus light), sidebar shell, components, responsive layout
- `src/naturalvoice/web/shell.js` (new): theme switch
- `src/naturalvoice/web/{index,studio,voicelab,samples}.html`: sidebar shell, theme boot script, Studio sticky aside
- `src/naturalvoice/web/sw.js`: cache `naturalvoice-v5` and `shell.js`
- `src/naturalvoice/server.py`: `_AppFiles` adds `Cache-Control: no-cache`
- `tests/test_brand.py`: revalidation test
- `README.md`, `CHANGELOG.md`, `docs/{studio,clean,voicelab,sample-collections}.md`, `PRODUCT.md`, `DESIGN.md` (new): user and design docs
- `library/knowledge/private/architecture/{system-overview,web-ui-architecture}.md` and `codebase-graph/**`: architecture and graph pages (two pages corrected by this audit)
