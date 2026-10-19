# Speech tags: design and behaviour

> **Audience:** maintainers. **User guide:** [`../../../../docs/speech-tags.md`](../../../../docs/speech-tags.md).
> **Requirements:** [`../../../requirements/in-work/prd-003-speech-tag-library/prd-003-speech-tag-library-index.md`](../../../requirements/in-work/prd-003-speech-tag-library/prd-003-speech-tag-library-index.md).
> **Source:** `src/naturalvoice/speech_tags.py`, `src/naturalvoice/tag_sounds.py`, `src/naturalvoice/tags_api.py`,
> render path in `src/naturalvoice/studio.py` (uncommitted working tree on `feature/speech-tag-library`).

## Purpose

Every tag a user writes is performed, never read aloud. Tags a voice cannot perform are removed and named in a
warning. Before this work, Kokoro read any tag other than `[pause]`/`[break]` as text, and only cloned voices had
sounds (9 Chatterbox event tokens).

## Catalog

`speech_tags.py` holds 56 canonical tags with 193 accepted spellings (`CATALOG_VERSION = 2`, `speech_tags.py:20`):

| Category | Count | Scope | Examples |
|---|---|---|---|
| sound | 13 | point | laugh, chuckle, sigh, gasp, breath, exhale |
| delivery | 24 | span (to sentence end) | whisper, shout, softly, slowly, trailing off |
| timing | 3 (+ `[pause Ns]`, `[break]`) | point | beat 0.8 s, short pause 0.3 s, long pause 1.5 s |
| hesitation | 13 | point, spoken | um, uh, hmm, uh-huh, you know |
| word | 3 | next word | emphasis, stammer, drawn out |

`catalog(voice_id)` (`speech_tags.py:597`) returns the syntax help and each tag with `available` and `how` for a
voice, using `support()` (`:573`) and `voice_kind()` (`:569`, `stock` / `custom` / `clone` from the id prefix).

## Parsing

`parse_tagged(text, voice_kind, clone_tags)` (`speech_tags.py:663`) returns `(segments, warnings)`:

- `("text", str, Style)`, `("pause", seconds)`, `("sound", tag_id, Style)`, `("filler", spoken, Style)`.
- Tags match `\[([^\[\]\n]{1,40})\]` (`:25`); bodies are normalised (case, whitespace) and resolved through the
  alias table (`normalise`, `resolve`, `:560-564`).
- Delivery tags push a style that lasts to the next sentence end (`SENTENCE_END`, `:28`), a `[/tag]`, or a reset
  (`[normal]`, `[neutral]`, `[reset]`, `[default]`, `:557`). Stacked styles are merged by `combine()` (`:633`):
  numeric values add or multiply, booleans OR.
- Next-word tags apply to the following word (`WORD`, `:29`); `stammer_word()` (`:656`) builds the stammer.
- Unknown or unavailable tags produce a warning and are dropped. `strip_tags()` (`:778`) removes all tags for
  engines without support (ElevenLabs, OpenAI; `tts.py:127-128`).

## Performing per voice kind

| Tag kind | Cloned voice | Stock or custom voice |
|---|---|---|
| 9 Chatterbox sounds (+ giggle→chuckle) | Inline token in the clone engine text | Clone-assist (below) |
| breath, inhale, exhale | `tag_sounds.synth_breath`, level-matched | same |
| delivery | Style: speed, pitch, gain, EQ, pause; `whisper` via `tag_sounds.whisperize` | same |
| timing | Exact silence; the voice's trailing silence is trimmed first | same |
| hesitation | Spoken as speech with micro-pauses | same, except `uh-huh` unavailable (ASR heard other words) |
| next word | Emphasis, stammer, stretch on one word | same |

Special spellings: `hmm` is spoken from phonemes (`FILLER_PHONEMES`, `speech_tags.py:34`); `uh` is spoken as
"uh..." so Kokoro does not say "a". Whisper is LPC noise resynthesis: each frame's spectral envelope is kept
and excited with noise, giving unvoiced speech of the same length (`tag_sounds.py:86-136`).

## Clone-assist sounds

`tag_sounds.stock_sound(voice_id, tag_id, seed)` (`tag_sounds.py:321`) gives a stock or custom voice a performed
sound in its own timbre:

```mermaid
sequenceDiagram
    participant R as Studio renderer
    participant TS as tag_sounds.stock_sound
    participant C as cache/tag_sounds
    participant K as Kokoro
    participant CE as Chatterbox worker
    R->>TS: stock_sound(voice, "laugh")
    TS->>C: look up sounds/<key>.npy
    alt cached
        C-->>TS: audio
    else not cached
        TS->>C: refs/<key>.wav exists?
        opt no private reference
            TS->>K: speak REF_TEXT in the voice
            K-->>TS: reference audio
            TS->>C: clone.prepare_reference -> refs/<key>.wav
        end
        TS->>CE: speak "[laugh] Okay." with the private reference
        CE-->>TS: sound + word
        TS->>TS: cut_before_word, fade, level-match
        TS->>C: save sounds/<key>.npy (atomic rename)
    end
    TS-->>R: 24 kHz float32 sound (or None)
```

- Prompt `"[{tag}] Okay."` (`tag_sounds.py:28`); `cut_before_word` (`:292`) keeps audio before the last gap of
  at least 60 ms ahead of a word of at least 0.2 s, fades 30 ms, and rejects results under 0.15 s (`:29-34`).
- Level is matched to the voice's active speech with a default offset of -5 dB (`:52`).
- Cache: `<DATA_DIR>/cache/tag_sounds/` with `refs/` and `sounds/` (`:247-251`). `cache_key` (`:264`) hashes
  voice, tag, variant, `SOUND_VERSION` and the clone engine version, so engine or recipe changes invalidate it.
  Writes go to a unique temporary file and are renamed into place.
- The private reference is never saved through `voices.save_clone`, so it never appears in the cloned-voice
  library.
- If the clone engine is not installed, `stock_sound` returns `None` and the sound is left out with a warning.
  The catalog's `how` text says such sounds need the cloning engine (whether the catalog also flips `available`
  when the engine is missing was not verified).
- First use costs about 30-50 s on the development Mac (reference plus one clone render); later uses read the cache.

## HTTP API

`tags_api.py` mounts `/api/tags` with the `local_request` dependency (loopback and same-origin, as other Studio
endpoints; `tags_api.py:13`). `GET /api/tags?voice=` returns `catalog()`; `POST /api/tags/preview`
(`{voice, tag, text?}`) renders the example sentence through the normal Studio line renderer as WAV.

## Writing assists

- `rewrite.naturalize` (`rewrite.py`, levels `off|subtle|conversational`) inserts fillers at 1 or 3 per 100 words,
  at clause boundaries, at least 6 words apart, never inside names, numbers or quotes; breaths only at paragraph
  starts or before sentences over 25 words.
- `scriptgen.allowed_tags(voices)` (`scriptgen.py:64`) gives the script writer only tags every cast voice supports.

## Verification approach

- Unit tests: `tests/test_speech_tags.py` (parser, aliases, catalog), `tests/test_tag_sounds.py` (DSP and
  signatures), `tests/test_tags_api.py` (routes, local-only), plus rewrite and scriptgen tests.
- Acoustic signatures (`tag_sounds.signature`, `:210`): whisper has a low voiced ratio; shout/softly change RMS by
  at least 2.5 dB (measured on af_heart); slowly/quickly change duration; beat produces a gap of the target length. These are engineering
  heuristics, not cited facts.
- ASR: `tests/test_asr.py` (42 slow tests) transcribes renders with Parakeet TDT 110M in the media engine
  (`sample_library.transcribe`, installed by `scripts/setup_media_engine.sh --asr`) and asserts no tag word is
  spoken, with positive controls, and that hesitations are heard. Skipped when the model is absent.
- Browser: `tests/browser_tags.cjs` covers the picker and the Tags tab.

## Research summary

- Chatterbox-Turbo's 9 event tags are the native clone sounds:
  https://github.com/resemble-ai/chatterbox/blob/5de7a54aa4e5e2baadb0182dde554908b48b85c2/gradio_tts_turbo_app.py#L9
- Span-style delivery tags that apply to the following text and stack follow ElevenLabs v3:
  https://elevenlabs.io/blog/eleven-v3-audio-tags-precision-delivery-control-for-ai-speech and
  https://help.elevenlabs.io/hc/en-us/articles/35869142561297
- One canonical tag with per-engine conversion follows TTS-Audio-Suite:
  https://github.com/diodiogod/TTS-Audio-Suite/blob/f7693bc1965a0d7daa0addfc5dfcef834a507d6b/web/tag-utilities.js#L543
- Breath and event vocabularies: CosyVoice
  https://github.com/FunAudioLLM/CosyVoice/blob/074ca6dc9e80a2f424f1f74b48bdd7d3fea531cc/cosyvoice/tokenizer/tokenizer.py#L250
- Disfluency rate about 6 per 100 words in conversation:
  https://www.sciencedirect.com/science/article/abs/pii/S0167639307001033 ; fillers about 4.5x likelier before a new
  point: https://pmc.ncbi.nlm.nih.gov/articles/PMC3134332/ ; uh signals a short delay, um a longer one:
  http://www.columbia.edu/~rmk7/HC/HC_Readings/Clark_Fox.pdf
- Durations: um about 0.6 s (https://pmc.ncbi.nlm.nih.gov/articles/PMC3097182), breath intake about 0.32-0.35 s and
  likelier before long utterances (https://pmc.ncbi.nlm.nih.gov/articles/PMC6818725/), read-speech pauses brief
  (~100 ms) and medium (~500 ms) (https://lead.ube.fr/wp-content/uploads/2024/07/Godde_et_al._2022.pdf).
- Design consequence: scripted voice-over stays far below conversational rates, so Subtle is about 1 filler per
  100 words.
