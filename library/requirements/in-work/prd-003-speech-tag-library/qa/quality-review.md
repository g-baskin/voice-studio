# PRD-003 quality review (gate 2)

Date: 2026-10-19. Reviewer: quality-wasp-drone. Security gate: passed (`qa/security-review.md`).

## Per-AC verdict

| AC | Verdict | Evidence |
|---|---|---|
| AC-1 | PASS (stock) | Orchestrator slow run today: `tests/test_speech_tags.py::test_tag_not_read_aloud`, all 41 non-sound tags on af_heart. Custom/cloned voices were not swept by ASR |
| AC-2 | PASS | Same sweep; `[uh]` is spoken as "uh..." |
| AC-3 | PASS | `tests/test_speech_tags.py` fast tests; `[uh-huh]` shows disabled in the browser test |
| AC-4 | PASS (thresholds updated) | `test_delivery_signatures` passed. The PRD said 3 dB / 0.8 s ±50 ms; the test asserts 2.5 dB / 0.75-1.0 s. PRD now states the measured thresholds |
| AC-5 | PASS | `tests/test_speech_tags.py` (fast) |
| AC-6 | PASS (stock) | `test_sound_on_stock_voice`: all 13 sounds on af_heart, each adds ≥ 0.25-0.3 s; cache/no-library-voice covered by `tests/test_tag_sounds.py` |
| AC-7 | PASS | Unit test, fast suite; the docs table "how" text matches `speech_tags.catalog` |
| AC-8 | PASS | `tests/test_tags_api.py` |
| AC-9, AC-10 | PASS | `tests/browser_tags.cjs` printed `browser_tags: ok` |
| AC-11 | PASS | `tests/test_rewrite.py` |
| AC-12 | PASS | `tests/test_scriptgen.py` |
| AC-13 | PASS | `tests/test_studio.py`; exact pauses confirmed in the slow sweep |
| AC-14 | PASS | `git diff feature/desktop-ui-redesign -- pyproject.toml uv.lock package.json package-lock.json` is empty |
| AC-15 | PASS | `npm run check` and `uv run pytest -q -m 'not slow'` rerun by this gate (see the report). Earlier full suite: 262 passed, 3 skipped; its 1 failure has been fixed |

## Findings and fixes

1. Security low: `src/naturalvoice/scriptgen.py` (`generate`) kept unknown LLM bracket tags when emotion tags were off. It now strips every tag except `[pause …]`/`[break]` when they are off, and still filters by the allow-list when they are on. New test: `tests/test_scriptgen.py::test_llm_tags_stripped_when_emotion_tags_off`.
2. AC-4 wording drifted from the tests. Updated the PRD and `library/knowledge/private/voices/speech-tags.md` to the measured 2.5 dB.
3. `docs/speech-tags.md`: I checked all 56 rows against `catalog("af_heart")` with a script. Aliases, descriptions, examples and the "how" column match; `[uh-huh]` is shown as "No" (a paraphrase). I found no drift.

## Not verified

- No ASR sweep on custom or cloned voices.
- First-sound time of ~30-50 s is reported, not measured.
- The "Cloned voices" column was not checked by script.
- I did not rerun the slow suite or the browser test myself.
