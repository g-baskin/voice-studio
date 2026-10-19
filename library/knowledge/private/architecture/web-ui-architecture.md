# Web UI architecture

> Category: Architecture | Version: 1.0 | Date: October 2026 | Status: Active

For engineers changing the browser pages: how the four pages share one shell and design system, how the theme is chosen and applied before first paint, and how the server and service worker keep cached files consistent.

**Related:**
- [`system-overview.md`](system-overview.md)
- [`../operations/setup-and-verification.md`](../operations/setup-and-verification.md)
- [`../../../requirements/in-work/prd-002-desktop-ui-redesign/prd-002-desktop-ui-redesign-index.md`](../../../requirements/in-work/prd-002-desktop-ui-redesign/prd-002-desktop-ui-redesign-index.md)
- [`../codebase-graph/concepts/web-theming-flow.md`](../codebase-graph/concepts/web-theming-flow.md)
- [`../codebase-graph/concepts/web-static-file-caching.md`](../codebase-graph/concepts/web-static-file-caching.md)

---

> Source state: the uncommitted desktop UI redesign on top of `63d7a43` (`dev`). Line numbers can shift while the UI is polished. `PRODUCT.md` and `DESIGN.md` at the repo root hold the product and visual rules; this page explains the mechanism, not the colour values.

## Why the UI is built this way

Voice Studio has no front-end build step. The browser pages are plain HTML, CSS and JavaScript files in `src/naturalvoice/web/`, served by the same FastAPI process as the API (see [`system-overview.md`](system-overview.md)). That keeps the app a single local process with no Node runtime at run time, but it means every page must carry its own markup for shared parts. The redesign keeps that model and makes the shared parts small and identical: one stylesheet of tokens and components (`app.css`), one tiny script for the shell (`shell.js`), and the same sidebar markup on each page.

The redesign changes presentation only. Element IDs are unchanged on all four pages, so page scripts (`workflow.js`, `studio.js`, `voicelab.js`, `clone.js`, `samples.js`, the Clean page's inline script) and the generated DOM declarations in `types/dom.d.ts` keep working.

## Page inventory

| Page | File | Sidebar group | Heading | Page script |
|---|---|---|---|---|
| Studio | `studio.html` | Create | Studio | `studio.js` |
| Clean | `index.html` (the app root) | Create | Clean | inline script, then `workflow.js` |
| Voice Lab | `voicelab.html` | Voices | Voice Lab | `voicelab.js`, `clone.js` (deferred) |
| Sample collections | `samples.html` | Voices | Voice sample collections | `samples.js` (module) |

Each page loads `app.css`, then its own `<style>` block for page-specific layout, then `shell.js` before its page script (for example `samples.html:126-127`). Only `index.html` registers the service worker (`index.html:349`).

## The shell

Every page wraps its content in the same structure: `.shell` is a two-column grid with a fixed-width sidebar and a flexible workspace (`app.css:84`). The sidebar holds the brand link, `nav.appnav` with two labelled groups, and a footer with the theme switch and the "Running on this computer" indicator (`samples.html:41-55`; styles at `app.css:85-101`). The current page's link carries `aria-current="page"`, which the CSS highlights. The group labels are `aria-hidden` so screen readers hear a plain list of four links.

Under 900 px the grid becomes one column and the sidebar turns into a sticky top bar; group labels and the indicator are hidden (`app.css:236-245`). There is no separate mobile navigation.

Studio adds its own layout inside the workspace: from 1240 px the page widens and splits into the script column and a sticky `aside.studio-side` that holds Export and Render (`studio.html:19-26`, `studio.html:221`). Below that width the aside stacks under the script.

```mermaid
flowchart TD
    page[Page HTML] --> bootScript[Inline data-theme-boot script]
    page --> appCss[app.css tokens and components]
    page --> pageStyle[Page style block]
    page --> shellJs[shell.js theme switch]
    page --> pageScript[Page script]
    appCss --> shellLayout[Sidebar shell and workspace]
    pageStyle --> pageLayout[Page layout such as studio-side]
```

## Design tokens

`app.css` opens with custom properties on `:root` (`app.css:6-27`). They are grouped by role rather than by colour: surfaces (app background, sidebar, card, raised, hover, lines, control borders), text (ink, muted, faint), accent (base, hover, text on accent, soft fill, line), state (bad, good, warn and their soft fills), plus radius, layout widths, shadows, the focus ring and the font stacks. Components such as buttons, cards, tabs and tables use only these properties, so a theme is just a different set of values. Page `<style>` blocks also use the tokens (for example `var(--accent)` in `samples.html`).

The dark values are the default. The light values appear twice: under `:root[data-theme="light"]` for an explicit choice (`app.css:28-40`) and under `@media (prefers-color-scheme: light) { :root:not([data-theme]) ... }` for a system preference (`app.css:41-55`). The duplication is deliberate: CSS cannot share one block between a selector and a media query without a build step. Keep the two blocks identical when changing light colours.

## Theming flow

The theme has three possible sources, in priority order: a saved choice in `localStorage` under `voicestudio-theme`, the operating system's `prefers-color-scheme`, and the dark default.

```mermaid
sequenceDiagram
    participant browser as Browser
    participant boot as data-theme-boot script
    participant css as app.css
    participant shell as shell.js
    participant store as localStorage
    browser->>boot: Parse head
    boot->>store: Read voicestudio-theme
    alt saved light or dark
        boot->>browser: Set html data-theme
    else nothing saved or storage blocked
        boot->>browser: Leave data-theme unset
    end
    browser->>css: Apply tokens for data-theme or system preference
    browser->>shell: Run after the shell markup
    shell->>browser: Label the switch for the current theme
    browser->>shell: User clicks the switch
    shell->>browser: Set html data-theme to the other theme
    shell->>store: Save the choice when storage allows
```

The boot script sits in `<head>` before the stylesheet link on every page (for example `index.html:12-13`), so a saved theme is in place before the first paint and the page never flashes the wrong colours. It accepts only `light` or `dark` and ignores storage errors. `shell.js` works out the current theme from `data-theme` or, when unset, from `matchMedia('(prefers-color-scheme: light)')` (`shell.js:6`), updates the button text and `aria-label`, and on click sets `data-theme` and tries to save it (`shell.js:12-18`). If storage is blocked the switch still applies to the current page. The switch's icon shows the theme it switches to and swaps through the same selectors as the tokens (`app.css:107-114`).

Once a user picks a theme, it overrides the system preference in that browser until site data is cleared; there is no "follow system" option in the switch. The choice is per browser profile and is not stored in the app's data folder.

## Caching and the service worker

Two caches sit between a code update and the browser, and both are handled.

The HTTP cache: the static mount uses `_AppFiles`, a `StaticFiles` subclass that adds `Cache-Control: no-cache` to every file response (`src/naturalvoice/server.py:246-256`). The browser may keep a copy but must revalidate it; Starlette's ETag makes that a cheap 304 when nothing changed. Without it, a browser could pair a heuristically cached old `app.css` with a new page's markup, which breaks the layout because the shell classes changed. `tests/test_brand.py:57` checks the header and the 304 for `studio.html`, `app.css` and `shell.js`.

The service worker: `sw.js` caches an app shell for offline use and installation (`sw.js:2-17`). The redesign renames the cache to `naturalvoice-v5` and adds `shell.js` to the list. On activate, older `naturalvoice-*` caches are deleted (`sw.js:20-30`). Fetches are network first with a cache fallback, and `/api/` requests and non-GET requests are never intercepted (`sw.js:31-37`). Because it is network first, an online user always gets current files; the cache name change matters for offline use and for clearing the old shell. When you add a file the shell needs offline, add it to `SHELL` and bump the cache name; `tests/test_brand.py:42` fails if `SHELL` lists a file that does not exist.

## Changing the UI safely

- Keep element IDs stable, or run `uv run python scripts/web_types.py --write` after changing IDs or tags (`AGENTS.md`).
- Change colours through the tokens, in both light blocks, and check both themes.
- Add a shared element to all four pages' sidebar markup; there is no template include.
- Run `npm run check`, `uv run pytest tests/test_brand.py` and the browser scripts described in [`../operations/setup-and-verification.md`](../operations/setup-and-verification.md).
