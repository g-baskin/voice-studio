# Product

**Voice Studio** is a local voice-production app. Everything runs on the user's computer: a FastAPI server serves plain HTML/CSS/JS from `src/naturalvoice/web/`. No account, no cloud.

- **Platform:** web (desktop-first, works down to ~420px wide).
- **Users:** solo creators and producers making narration, ads, podcasts and dubs who want studio-quality speech without uploading anything.
- **Mode:** Operate. Every page is a tool; scanability and calm outrank expression.
- **Positioning:** "like ElevenLabs but better": a premium desktop-app feel, easy on the eyes over long sessions, never the generic AI-generated look.

## Workspaces

- **Studio** (`studio.html`): scripts, lines, speakers, cast, delivery, rendering a mastered mix, captions, dubbing.
- **Clean** (`index.html`): reduce metallic tone, echo and harshness in existing audio or video; also text to voice.
- **Voice Lab** (`voicelab.html`): browse stock voices; create custom voices (Design = blend, Describe, Match); create cloned voices (Clone). Custom voices and cloned voices are distinct categories; "user-created voice" covers both.
- **Sample collections** (`samples.html`): curated sample sets.

## Brand commitments (owner decisions)

- Dark-first, with a matching light theme that follows the system unless the user picks one.
- Warm graphite neutrals with a soft amber accent.
- Full desktop shell: persistent left sidebar.
- No external fonts, CDNs or dependencies; the existing logo/icons stay.
