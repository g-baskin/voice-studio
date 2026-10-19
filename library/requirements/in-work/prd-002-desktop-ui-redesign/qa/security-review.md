# Security review: PRD-002 desktop UI redesign

Gate 1 of the Ship Gate (security-wasp-drone, security-stinger). Scope: the full uncommitted diff on `feature/desktop-ui-redesign` against `dev` 63d7a43, including untracked files. Date: 2026-10-18.

Pre-flight: there is no QA report for this branch yet, so the gate order is correct.

## Verdict

Passed. No Critical, High or Medium findings. No code changes were made.

## Findings

| Severity | Finding | Location |
| --- | --- | --- |
| Critical | None detected | - |
| High | None detected | - |
| Medium | None detected | - |
| Low / info | The inline `<script data-theme-boot>` in each page means a strict CSP added later would need a `sha256-` hash for it, or the script moved into a file. There is no CSP today, so nothing breaks now. | `src/naturalvoice/web/index.html:12`, `studio.html:12`, `voicelab.html:12`, `samples.html:9` |

## Surfaces checked

- **Static serving (`_AppFiles`)** (`src/naturalvoice/server.py:246-256`): it only overrides `file_response` to set `Cache-Control: no-cache` on the response that the parent class already built. Path lookup, traversal protection, `html=True` index and 404 handling, and the served directory (`WEB`) are the same. Mount order is unchanged: the API routers and `SampleUploadLimit` middleware are still registered before the `/` mount (`server.py:232-243`). The only removed server line is the old mount.
- **Theme boot script**: it reads `localStorage['voicestudio-theme']` and sets `dataset.theme` only when the value is exactly `'light'` or `'dark'`. Storage errors are caught. The script is identical on all 4 pages.
- **`src/naturalvoice/web/shell.js`**: it writes only fixed strings, using `textContent` and `setAttribute('aria-label', …)`, and stores only `'light'`/`'dark'`. It does not use `innerHTML` or eval, and reads no input from the user or the network.
- **Markup**: no added line in the diff contains `innerHTML`, `outerHTML`, `insertAdjacentHTML`, `document.write` or `eval`. The new elements are static same-origin nav links and inline decorative SVGs (`aria-hidden`). No inline event handlers and no external resources were added.
- **CSS**: the one new `url()` is a `data:image/svg+xml` chevron with no script content. No `@import` or remote URLs were added.
- **Service worker** (`src/naturalvoice/web/sw.js:2-7`): the cache name moved to `naturalvoice-v5` and `shell.js` was added to the same-origin shell list. Nothing else changed.
- **Sample library invariant (loopback + same-origin only)**: no files in `sample_library_api` changed and no routes changed, so the invariant is untouched.
- **Supply chain**: `package.json`, `package-lock.json`, `pyproject.toml` and `uv.lock` are unchanged. No dependencies were added.
- **Docs and knowledge files** (`DESIGN.md`, `PRODUCT.md`, `library/knowledge/**`, `docs/*.md`, `CHANGELOG.md`, `README.md`): scanned for absolute local paths, secrets, keys, tokens and passwords. The only hits were design "tokens" and an existing description of the API-key field in `docs/studio.md`. No secrets or local paths were found.

## Not applicable (SvelteKit-stack catalog)

The following catalog sections do not apply to this stack: SvelteKit (`{@html}`, load functions, `hooks.server.ts`, form-action CSRF), Neon/Drizzle (RLS, tenant isolation, SQL injection), WorkOS sessions, Stripe and GoHighLevel webhooks, Vercel WAF, HSTS and rate limiting, Doppler env routing, and Sentry/PostHog PII. The app is local-only FastAPI on loopback with plain HTML/CSS/JS, and the diff adds no auth, database, webhook, telemetry or env handling.

## Checks

- `npm run check`: exit 0 (DOM declarations match, code graph matches, mypy clean, 3 tsc projects clean).
- `NATURALVOICE_DATA=/tmp/vs-ui-pytest NATURALVOICE_MODELS=<dev models> uv run pytest -q`: exit 0, 167 passed, 8 skipped.
