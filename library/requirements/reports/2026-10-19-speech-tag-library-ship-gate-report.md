---
title: Speech tag library: Ship Gate report
date: 2026-10-19
branch: feature/speech-tag-library
base: feature/desktop-ui-redesign (02853c6), itself on dev (63d7a43)
status: gates passed; awaiting owner approval before any commit or merge
---

# Speech tag library: Ship Gate report

Scope: [PRD-003](../in-work/prd-003-speech-tag-library/prd-003-speech-tag-library-index.md), the
speech tag library (56 tags, 193 accepted spellings), clone-assist sounds for built-in and custom
voices, the Studio tag picker, the Voice Lab Tags tab, the natural speech rewrite option, tag-aware
script generation, the optional offline speech-recognition check, and the documentation for all of it.

## Gate 1: Security

Passed: no Critical, High or Medium findings. Three Low notes; the script-generator one was fixed in
gate 2. Report: [qa/security-review.md](../in-work/prd-003-speech-tag-library/qa/security-review.md).

## Gate 2: Quality

Passed: AC-1 to AC-15 met on the built-in voice `af_heart`. Fixes: unknown model-written tags are
now stripped when emotion tags are off; PRD thresholds aligned with the tests. Not yet proven on
custom or cloned voices by the speech-recognition sweep.
Report: [qa/quality-review.md](../in-work/prd-003-speech-tag-library/qa/quality-review.md).

## Gate 3: Repository health (orchestrator, local clone only)

| Check | Result |
|---|---|
| Branch | `feature/speech-tag-library`, stacked on the unmerged `feature/desktop-ui-redesign` |
| Dependencies | `pyproject.toml`, `uv.lock`, `package.json`, `package-lock.json` and engine lockfiles unchanged; one optional model download (hash-pinned) |
| CI and `.gitignore` | Unchanged; CI stays disabled at the owner's request |
| Local-only artefacts | `engines/media/.venv` is a local link to the main checkout's media engine for testing; it must not be committed. Downloaded models are ignored by `engines/*/models/` |
| Docs | No absolute local paths |

## Verification evidence

| Check | Result |
|---|---|
| `npm run check` | exit 0 |
| Fast tests (`pytest -m "not slow"`) | 211 passed, 3 skipped |
| Full suite (earlier run, before final fixes) | 262 passed, 3 skipped, 1 failed (stale spelling test, fixed) |
| Speech-recognition sweep: every non-sound tag on `af_heart` is not read aloud; hesitations are heard | 41 of 41 pass |
| All 13 sounds on `af_heart` (clone-assist and breaths) | 13 of 13 pass |
| Delivery signatures (whisper, shout, softly, slowly, quickly, beat, excited vs sad) | pass |
| Browser `tests/browser_tags.cjs` | ok |
| Impeccable detector | exit 0 |

## Not verified

- Speech-recognition sweep on custom and cloned voices.
- The ten extra Chatterbox style tokens (angry, whispering and others) are not used: untested.
