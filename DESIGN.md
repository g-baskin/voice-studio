# Design system

Source of truth: `src/naturalvoice/web/app.css`. Page files hold only page layout. Theme: `html[data-theme]` set by `shell.js` (localStorage `voicestudio-theme`); without it, `prefers-color-scheme` decides.

## Colors

| Token | Dark | Light | Use |
|---|---|---|---|
| `--app` | #121110 | #eeedea | page background |
| `--sidebar` | #0e0d0c | #e5e3df | sidebar |
| `--bg` | #181715 | #f5f4f2 | inputs, inset areas |
| `--card` | #1c1b19 | #fcfcfb | cards |
| `--raise` / `--hover` | #24221f / #2b2925 | #eae8e4 / #e0ddd8 | secondary buttons, selected nav, hover |
| `--line` / `--line-strong` | #2d2a26 / #3d3934 | #dcd9d4 / #c6c2bb | dividers, card edges |
| `--control` | #6f685f | #85807a | input borders, slider tracks (>=3:1 on field) |
| `--ink` | #ede8e0 | #24201b | primary text |
| `--muted` | #a49d92 | #57524b | secondary text (>=5.4:1 everywhere) |
| `--faint` | #999287 | #625d56 | tertiary text, labels, placeholders (>=4.5:1 on every surface incl. hover) |
| `--accent` | #e3a55b | #9c5a12 | primary action, current item, focus |
| `--bad` / `--good` / `--warn` | #ec8c7e / #93c9a0 / #e2c56a | #b03a2a / #2f7046 / #8a6100 | status; `*-soft` tints for backgrounds |

Light neutrals are low-chroma stone greys, not cream; warmth comes from the amber accent.

## Type

System UI stack (`--font`), `--mono` for ids and code. Body 14px/1.55; h1 22px/650; h2 15px/600; labels 13px/550; section labels 11px uppercase `--faint`.

## Shape and depth

`--radius` 10px (cards), `--radius-sm` 7px (controls), pills 99px. Cards: 1px `--line` + subtle `--shadow`. Popovers: `--shadow-pop`. Focus: 2px accent outline or `--ring`.

## Components

Shell (`.shell`, `.sidebar`, `.appnav`, `.workspace`, `.page` rail 1180px); `.card`; `.btn` (primary, `.secondary`, `.danger`, `.small`, pressed); `.tabs` segmented control; form controls; `.note` (warn tint + thin warn border, no side stripe); `.badge`/`.tag`; `.progress`/`.bar`; tables.

## Rules

- Under 900px the sidebar becomes a top bar: brand + theme switch on row one, navigation below.
- Progress fills are width-driven by JS and do not animate width.
- No side-stripe borders, no gradients on surfaces, no new fonts. Motion off under `prefers-reduced-motion`.
