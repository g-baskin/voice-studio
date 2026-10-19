# Changelog

Notable changes to Voice Studio, grouped using Keep a Changelog categories.
The current source version is **0.3.0**. No Git tag or GitHub release has been published;
all entries below describe unreleased source, not historical releases.

## [Unreleased]

### Added

- Local voice cleanup, multi-voice Studio scripts, captions, dubbing, voice design and consent-gated cloning
  in the initial source snapshot (`7962b18`, 2026-10-18).
- Voice Studio branding, banner and app icons (`4e17b0f`).
- An optional environment settings example and explicit loading instructions (`bb599bd`).
- A build and manual release guide, with a regression check for product version consistency.
- Voice sample collections in Voice Lab: import a local audio or video file or one public YouTube video,
  review locally detected speakers with optional background separation, and save approved samples per
  person from multiple recordings. Build new cloning reference versions without replacing older ones,
  compare them on the same sentence and mark a preferred version. This improves the references used
  for cloning; it does not train a model (`0a207b3`).
- An optional, separately installed media engine for sample collections, set up with
  `scripts/setup_media_engine.sh`; the main and Chatterbox environments are not changed (`0a207b3`).
- A light theme to match the dark one. The app follows your system's light or dark setting until you choose a
  theme with the switch in the sidebar; the choice is remembered in that browser and applied before the page
  appears, so there is no flash of the wrong theme.

- A speech tag library: 56 tags (sounds, delivery, timing, hesitations and next-word stress) with 193 accepted
  spellings, written as `[laugh]`, `[whisper]`, `[um]`, `[beat]` and so on. Delivery tags last to the end of the
  sentence, close with `[/tag]` or reset with `[normal]`, and stack. Cloned voices perform 9 sounds natively;
  built-in and custom voices get them through a private, cached cloned copy (the first use takes about 30-50 s).
  Breaths are synthesised and `[whisper]` produces a real whisper. Tags also work in Clean text-to-voice; the
  ElevenLabs and OpenAI engines strip them. See `docs/speech-tags.md`.
- A searchable **Tags** picker under each Studio line, with tags the voice can't perform greyed out, and a
  **Tags** tab in Voice Lab to hear every tag in any voice.
- A **Natural speech** option (Off, Subtle, Conversational) in Rewrite for speech that adds a few hesitations,
  breaths and beats at research-based densities, and per-voice tag lists for the AI script writer.
- An optional offline speech recogniser (`scripts/setup_media_engine.sh --asr`, one model download, no new
  packages) that lets the tests prove no tag is ever read aloud.

### Changed

- Unknown or unavailable `[tags]` are now removed with a warning instead of being read aloud.
- `[pause]`, `[break]` and timing tags are now exact: the voice's trailing silence is trimmed before the pause.
- The `[uh]` hesitation is spoken as "uh..." so it is no longer heard as "a".

- A new desktop look across all pages: a warm, dark-first design with a soft amber accent, shared by Clean,
  Studio, Voice Lab and Sample collections.
- Navigation moved from the top header to a left sidebar on every page, grouped as Create (Studio, Clean) and
  Voices (Voice Lab, Sample collections), with a "Running on this computer" indicator. On narrow windows it
  becomes a bar across the top. The Clean page heading is now "Clean", and Voice Lab's separate sample
  collections link at the top of the page is replaced by the sidebar entry.
- Studio on wide windows (1240 px and up) shows the script on the left and Export and Render in a panel on the
  right that stays in view while you scroll.
- Voice Lab uses segmented tabs, highlights the voice under the pointer and keeps list actions quieter until
  you hover or focus a voice.
- Nothing else changed: buttons, settings and features work as before.

### Fixed

- Python's reported version and the macOS launcher's version now match the package's `0.3.0` source version.
- After an update, the browser no longer shows new pages with an old cached stylesheet: the app now asks the
  browser to check every page file for changes, and the offline copy is refreshed.

[Unreleased]: https://github.com/g-baskin/voice-studio/commits/dev
