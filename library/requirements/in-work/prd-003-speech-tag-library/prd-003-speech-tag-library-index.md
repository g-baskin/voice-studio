# PRD-003: Speech tag library *(Retroactive)*

> **Status:** In work (implementation uncommitted on `feature/speech-tag-library`)
> **Priority:** - *(retroactive - the work is built)*
> **Written:** October 2026
> **Retroactive:** Yes - written after implementation from the uncommitted working tree on top of `feature/desktop-ui-redesign`. Line numbers refer to that working tree and may shift.
> **Schema changes:** None to stored projects or voices. New cache folder `<data>/cache/tag_sounds/`; new routes `GET /api/tags`, `POST /api/tags/preview`.

---

## What was built

A library of **speech tags** that are performed, never read aloud. Design detail: [`../../../knowledge/private/voices/speech-tags.md`](../../../knowledge/private/voices/speech-tags.md). User guide: [`../../../../docs/speech-tags.md`](../../../../docs/speech-tags.md).

- **Catalog and parser.** `src/naturalvoice/speech_tags.py`: 56 tags (13 sounds, 24 delivery, 3 timing, 13 hesitations, 3 next-word) with 193 accepted spellings; `parse_tagged` (`speech_tags.py:663`) returns text, pause, sound and filler segments with a style, plus warnings. Point tags act in place; delivery tags last to the sentence end, `[/tag]` or `[normal]`, and stack; next-word tags change one word. Unknown or unavailable tags are removed with a warning.
- **Performance per voice kind.** Cloned voices perform the 9 native Chatterbox sounds inline. Stock and custom voices get those sounds by clone-assist (`tag_sounds.stock_sound`, `tag_sounds.py:321`): a private Kokoro reference, the cloning engine performs the sound, it is cut, level-matched and cached under `<data>/cache/tag_sounds`, and never added to the cloned-voice library. Breaths are synthesised; whisper uses LPC noise resynthesis (`tag_sounds.whisperize`, `:99`). `uh-huh` is unavailable on stock voices (misheard); `hmm` is spoken from phonemes; `uh` is spoken as "uh...". Pauses are exact: the voice's trailing silence is trimmed before a pause.
- **API.** `src/naturalvoice/tags_api.py`: `GET /api/tags?voice=` (catalog with `available`/`how` per voice) and `POST /api/tags/preview` (WAV via the Studio line renderer), loopback and same-origin only (`tags_api.py:13`).
- **UI.** Studio line **Tags** picker (searchable, grouped, unavailable tags greyed); Voice Lab **Tags** tab listening page; **Natural speech** option (off/subtle/conversational) in Rewrite for speech (`rewrite.naturalize`); script generator receives per-cast tag allow-lists (`scriptgen.allowed_tags`, `scriptgen.py:64`). Clean text-to-voice performs tags; ElevenLabs and OpenAI strip them (`tts.py:127-128`).
- **Verification.** Optional offline ASR (Parakeet TDT 110M in the media engine, `scripts/setup_media_engine.sh --asr`, `sample_library.transcribe`) used by 42 slow tests in `tests/test_asr.py`.

## Goals

- Every tag a user writes is performed and sounds like what it means, or is removed with a clear warning.
- One syntax across Studio, Voice Lab and Clean, for every voice kind.
- Natural-sounding hesitations without over-use in scripted voice-over.

## Non-goals (NOT built)

- No new Python or npm packages; the only addition is one optional ASR model download.
- No acted emotion model: delivery tags are speed, pitch, level, EQ and pause approximations.
- No tags for ElevenLabs or OpenAI engines (stripped).
- No change to how cloned voices or projects are stored.

## Source workflow and evidence

**Source identity:** `voice-studio-tags` worktree, branch `feature/speech-tag-library`, base `feature/desktop-ui-redesign`.
**Template origin:** library-stinger PRD template, following the shape of PRD-001 and PRD-002.
**Maintenance owner and review triggers:** repo owner; changes to `speech_tags.py`, `tag_sounds.py`, `tags_api.py`, the Studio render path, `rewrite.naturalize` or `scriptgen.allowed_tags`.

| Claim | Status | Locator | Verification owner |
|---|---|---|---|
| Catalog counts (56 tags, 193 spellings) | SOURCE_OBSERVED (printed from `speech_tags.catalog`) | `speech_tags.py:597` | library-wasp-drone |
| Behaviour described above | SOURCE_OBSERVED | file:line citations | library-wasp-drone |
| ASR, signature and browser tests pass | PASSED 2026-10-19 (orchestrator run: slow ASR sweep 41 non-sound tags + 13 sounds on af_heart, delivery signatures, `browser_tags: ok`; see `qa/quality-review.md`) | `tests/test_speech_tags.py`, `tests/browser_tags.cjs` | quality-wasp-drone |
| First sound takes ~30-50 s | REPORTED by the build workers, not re-measured | - | owner |

## Acceptance criteria

| ID | Criterion | How to test |
|---|---|---|
| AC-1 | Every catalog tag available on a voice is performed and its tag word is not read aloud, for stock, custom and cloned voices. | `tests/test_asr.py` (needs `--asr` model): ASR transcript of each render contains no tag word; positive controls catch the word when spoken. |
| AC-2 | Hesitation tags are heard as the hesitation (um, uh, hmm and so on). | `tests/test_asr.py`: the filler is found in the transcript and nothing extra. |
| AC-3 | Unknown tags, and tags a voice can't perform (e.g. `[uh-huh]` on a stock voice), are removed with a warning naming them, never spoken. | `tests/test_speech_tags.py`; render `Hello [bogus] there` and check the warning and the transcript. |
| AC-4 | Delivery signatures hold: `[whisper]` voiced ratio < 0.5× neutral; `[shout]` RMS ≥ 2.5 dB up and `[softly]` ≥ 2.5 dB down; `[slowly]` > 1.1× and `[quickly]` < 0.92× neutral duration; `[beat]` longest silent gap 0.75-1.0 s; `[excited]` mean f0 above `[sad]` (measured thresholds, af_heart). | `tests/test_speech_tags.py::test_delivery_signatures` with `tag_sounds.signature`. |
| AC-5 | Syntax: delivery tags end at the sentence end, `[/tag]` or `[normal]`, and stack; next-word tags affect one word; aliases and case resolve to one id. | `tests/test_speech_tags.py`. |
| AC-6 | Sounds on stock and custom voices come from clone-assist, are cached under `<data>/cache/tag_sounds`, are reused on the second call, and add no voice to the cloned-voice library. | `tests/test_tag_sounds.py`; list `voices` before and after. |
| AC-7 | Without the cloning engine, clone-assist sounds are left out with a warning and nothing is read aloud. | Unit test with `clone.installed()` false. |
| AC-8 | `GET /api/tags?voice=` returns all 56 tags with `available`/`how` for that voice; `POST /api/tags/preview` returns WAV; both refuse non-local or cross-origin requests. | `tests/test_tags_api.py`. |
| AC-9 | Studio Tags picker is searchable by tag, alias or description, grouped by category, inserts at the cursor and greys out unavailable tags with the reason. | `tests/browser_tags.cjs`. |
| AC-10 | Voice Lab Tags tab lists tags for the chosen voice, filters by search and plays each example. | `tests/browser_tags.cjs`. |
| AC-11 | Natural speech: off adds nothing; subtle adds at most ~1 event per 100 words, conversational ~3; events at clause boundaries, at least 6 words apart, never inside names, numbers or quotes; breaths only at paragraph starts or before sentences over 25 words. | `tests/test_rewrite.py`. |
| AC-12 | The script generator only offers tags every cast voice supports. | `tests/test_scriptgen.py`. |
| AC-13 | Pauses are exact (trailing voice silence trimmed); ElevenLabs/OpenAI receive text with tags stripped. | `tests/test_studio.py`; `speech_tags.strip_tags`. |
| AC-14 | No new packages: `pyproject.toml`, `uv.lock`, `package.json`, `package-lock.json` unchanged; only the optional ASR model is downloaded. | `git diff feature/desktop-ui-redesign -- pyproject.toml uv.lock package.json package-lock.json` is empty. |
| AC-15 | Checks pass. | `npm run check` and `uv run pytest -q` (ASR tests skip without the model). |
