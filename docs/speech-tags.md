# Speech tags

Speech tags are words in square brackets, such as `[laugh]`, `[whisper]` or `[um]`, that you type into a script line
to change how it is performed. A tag is always performed or removed: it is never read aloud as a word.

Tags work in the Studio, in Voice Lab previews and on the Clean page's text-to-voice. The ElevenLabs and OpenAI
engines don't support them, so tags are stripped before text is sent to those engines.

## Quick start

```text
[sigh] Fine. Let's do it again.
[whisper] Don't tell anyone. Okay?
We need the, [uh] the blue one.
And the winner is [beat] you.
I said [emphasis] tomorrow, not today.
```

In the Studio, click **Tags** under a line to pick a tag instead of typing it. To hear every tag in a voice, use the
**Tags** tab in Voice Lab.

## Syntax

- **Point tags** (sounds, hesitations, timing) act where they sit: `[laugh]`, `[um]`, `[beat]`, `[pause 1.5s]`,
  `[pause 300ms]`, `[break]`. Pauses are clamped to 0.1-10 s; `[break]` is a 1.2 s paragraph pause. Pauses are exact:
  the voice's own trailing silence is trimmed before the pause is added.
- **Delivery tags** last from the tag to the end of the sentence (`.`, `!`, `?` or the end of the line). End one
  earlier with `[/tag]`, for example `[whisper] keep this quiet [/whisper] and this normal.` `[normal]` ends all
  of them. Delivery tags stack: `[nervous][softly] I think so.`
- **Next-word tags** (`[emphasis]`, `[stammer]`, `[drawn out]`) change only the next word.
- Tags are not case-sensitive and extra spaces are ignored. Each tag has several accepted spellings (193 in
  total for 56 tags), all listed below.
- **Unknown tags** and tags a voice can't perform are removed, and a warning names them. They are never spoken.

## Which voices can perform what

- **Cloned voices** perform 9 sounds natively in the cloning engine: `[clear throat]`, `[sigh]`, `[shush]`,
  `[cough]`, `[groan]`, `[sniff]`, `[gasp]`, `[chuckle]`, `[laugh]` (`[giggle]` is performed as a soft chuckle).
  Delivery, timing, hesitation and next-word tags work too.
- **Built-in (stock) and custom voices** get sounds through *clone-assist*: Voice Studio makes a private cloned copy
  of the voice from a short Kokoro recording, has the cloning engine perform the sound, cuts it out and matches its
  level. The private copy is not added to your cloned voices. This needs the cloning engine to be installed.
- **First use of a sound** on a built-in or custom voice takes roughly 30-50 seconds on an Intel Mac. After that the
  sound is cached in the data folder (`cache/tag_sounds`) and is instant.
- Breaths (`[breath]`, `[inhale]`, `[exhale]`) are synthesised and level-matched, so they need no cloning engine.
- `[whisper]` turns speech into true unvoiced whisper, not just quieter speech.
- Delivery tags are honest approximations built from speed, pitch, level, EQ and pause length. `[sarcastic]` and
  `[crying]` are rougher approximations: they don't change the pitch contour.
- `[uh-huh]` is cloned voices only: built-in voices say it as other words. `[hmm]` is spoken from phonemes so it
  sounds like a hum, and `[uh]` is spoken as "uh..." so it isn't heard as "a".

## Tag reference

### Sounds

| Tag | Also accepted | What it does | Example | Built-in and custom voices | Cloned voices |
|---|---|---|---|---|---|
| `[laugh]` | `[laughs]`, `[laughing]`, `[laughter]`, `[big laugh]` | A short, open laugh. | That's the best news all week. [laugh] I mean it. | Performed by a matching cloned version of this voice (first use takes about 30-50 s); needs the cloning engine | Native cloned-voice sound |
| `[chuckle]` | `[chuckles]`, `[chuckling]` | A quiet, amused chuckle. | Well, [chuckle] that didn't go to plan. | Performed by a matching cloned version of this voice (first use takes about 30-50 s); needs the cloning engine | Native cloned-voice sound |
| `[giggle]` | `[giggles]`, `[giggling]`, `[snicker]`, `[snickers]` | A light giggle (performed as a soft chuckle). | Stop it, [giggle] you're terrible. | Performed by a matching cloned version of this voice (first use takes about 30-50 s); needs the cloning engine | Native cloned-voice sound |
| `[sigh]` | `[sighs]`, `[sighing]` | An audible, weary sigh. | [sigh] Fine. Let's do it again. | Performed by a matching cloned version of this voice (first use takes about 30-50 s); needs the cloning engine | Native cloned-voice sound |
| `[gasp]` | `[gasps]`, `[gasping]` | A sharp, surprised intake of breath. | [gasp] You found it! | Performed by a matching cloned version of this voice (first use takes about 30-50 s); needs the cloning engine | Native cloned-voice sound |
| `[cough]` | `[coughs]`, `[coughing]` | A single cough. | Excuse me. [cough] Where was I? | Performed by a matching cloned version of this voice (first use takes about 30-50 s); needs the cloning engine | Native cloned-voice sound |
| `[clear throat]` | `[clears throat]`, `[clearing throat]`, `[ahem]`, `[throat clear]` | Clearing the throat before speaking. | [clear throat] Can I have everyone's attention? | Performed by a matching cloned version of this voice (first use takes about 30-50 s); needs the cloning engine | Native cloned-voice sound |
| `[sniff]` | `[sniffs]`, `[sniffle]`, `[sniffles]`, `[sniffing]` | A short sniff. | [sniff] Something smells good in here. | Performed by a matching cloned version of this voice (first use takes about 30-50 s); needs the cloning engine | Native cloned-voice sound |
| `[groan]` | `[groans]`, `[groaning]`, `[ugh]` | A frustrated groan. | [groan] Not another meeting. | Performed by a matching cloned version of this voice (first use takes about 30-50 s); needs the cloning engine | Native cloned-voice sound |
| `[shush]` | `[shh]`, `[shhh]`, `[hush]`, `[shushes]` | A hushing 'shh'. | [shush] The baby's asleep. | Performed by a matching cloned version of this voice (first use takes about 30-50 s); needs the cloning engine | Native cloned-voice sound |
| `[breath]` | `[breathes]`, `[breathing]`, `[takes a breath]` | A natural breath before speaking. | [breath] Here's what happened next. | Synthesised breath, level-matched to the voice | Synthesised breath, level-matched to the voice |
| `[inhale]` | `[inhales]`, `[breathes in]`, `[deep breath]` | A deeper in-breath. | [inhale] Okay. I'm ready. | Synthesised breath, level-matched to the voice | Synthesised breath, level-matched to the voice |
| `[exhale]` | `[exhales]`, `[breathes out]` | A relieved out-breath. | We made it. [exhale] Finally. | Synthesised breath, level-matched to the voice | Synthesised breath, level-matched to the voice |

### Delivery (until the end of the sentence)

| Tag | Also accepted | What it does | Example | Built-in and custom voices | Cloned voices |
|---|---|---|---|---|---|
| `[whisper]` | `[whispers]`, `[whispering]` | Whispered: breathy, unvoiced and close. | [whisper] Don't tell anyone. Okay? | Delivery change until the end of the sentence | Delivery change until the end of the sentence |
| `[shout]` | `[shouts]`, `[shouting]`, `[yelling]`, `[yells]` | Projected and loud, higher and brighter. | [shout] Everybody out, now! | Delivery change until the end of the sentence | Delivery change until the end of the sentence |
| `[excited]` | `[enthusiastic]`, `[thrilled]` | Faster, higher and brighter. | [excited] We actually won! | Delivery change until the end of the sentence | Delivery change until the end of the sentence |
| `[happy]` | `[cheerful]`, `[joyful]`, `[joyfully]` | Light and smiling. | [happy] It's so good to see you. | Delivery change until the end of the sentence | Delivery change until the end of the sentence |
| `[sad]` | `[sadly]`, `[sorrowful]`, `[melancholy]` | Slower, lower and quieter. | [sad] I really thought it would work. | Delivery change until the end of the sentence | Delivery change until the end of the sentence |
| `[angry]` | `[angrily]`, `[frustrated]`, `[annoyed]` | Clipped, louder and harder. | [angry] I told you twice already. | Delivery change until the end of the sentence | Delivery change until the end of the sentence |
| `[calm]` | `[calmly]`, `[soothing]`, `[gently]` | Slow, even and soft. | [calm] Take a breath. You're doing fine. | Delivery change until the end of the sentence | Delivery change until the end of the sentence |
| `[serious]` | `[stern]`, `[serious tone]`, `[gravely]` | Lower and measured. | [serious] This matters more than you think. | Delivery change until the end of the sentence | Delivery change until the end of the sentence |
| `[warm]` | `[friendly]`, `[kindly]` | Friendly, fuller and softer on top. | [warm] Thanks for being here with us. | Delivery change until the end of the sentence | Delivery change until the end of the sentence |
| `[nervous]` | `[anxious]`, `[timid]`, `[timidly]`, `[hesitant]`, `[hesitantly]` | Hurried, higher and a little quieter. | [nervous] I'm not sure this is going to work. | Delivery change until the end of the sentence | Delivery change until the end of the sentence |
| `[sarcastic]` | `[dry]`, `[deadpan]`, `[flatly]`, `[sarcastically]` | Dry and slow (an approximation: pitch contour is not changed). | [sarcastic] Oh, great. Another update. | Delivery change until the end of the sentence (an approximation) | Delivery change until the end of the sentence (an approximation) |
| `[dramatic]` | `[dramatic tone]`, `[dramatically]` | Slower with longer pauses and more weight. | [dramatic] And then, everything changed. | Delivery change until the end of the sentence | Delivery change until the end of the sentence |
| `[mysterious]` | `[suspicious]`, `[suspicious tone]`, `[secretive]` | Low, slow and hushed. | [mysterious] Nobody knows where it came from. | Delivery change until the end of the sentence | Delivery change until the end of the sentence |
| `[surprised]` | `[astonished]`, `[shocked]` | Higher and quicker. | [surprised] Wait, you're here already? | Delivery change until the end of the sentence | Delivery change until the end of the sentence |
| `[fearful]` | `[fear]`, `[scared]`, `[afraid]`, `[frightened]` | Quiet, higher and rushed. | [fearful] Did you hear that? | Delivery change until the end of the sentence | Delivery change until the end of the sentence |
| `[crying]` | `[tearful]`, `[tearfully]`, `[sobbing]` | Low, slow and unsteady (an approximation). | [crying] I just miss them so much. | Delivery change until the end of the sentence (an approximation) | Delivery change until the end of the sentence (an approximation) |
| `[questioning]` | `[curious]`, `[curiously]`, `[puzzled]` | Lighter and slightly raised. | [questioning] You're sure about that? | Delivery change until the end of the sentence | Delivery change until the end of the sentence |
| `[narration]` | `[narrator]`, `[storytelling]` | Even, unhurried storytelling. | [narration] The town had been quiet for years. | Delivery change until the end of the sentence | Delivery change until the end of the sentence |
| `[advertisement]` | `[ad read]`, `[commercial]`, `[promo]` | Bright, punchy and upbeat. | [advertisement] Order today and save twenty percent. | Delivery change until the end of the sentence | Delivery change until the end of the sentence |
| `[softly]` | `[quietly]`, `[soft]` | Quieter and gentler. | [softly] Goodnight, little one. | Delivery change until the end of the sentence | Delivery change until the end of the sentence |
| `[loudly]` | `[loud]`, `[projecting]` | Louder and more projected. | [loudly] Can everyone hear me at the back? | Delivery change until the end of the sentence | Delivery change until the end of the sentence |
| `[slowly]` | `[slows down]`, `[deliberate]`, `[deliberately]`, `[slower]` | Noticeably slower. | [slowly] Read the instructions carefully. | Delivery change until the end of the sentence | Delivery change until the end of the sentence |
| `[quickly]` | `[rushed]`, `[rapid-fire]`, `[fast]`, `[faster]`, `[hurried]` | Noticeably faster with shorter pauses. | [quickly] Terms and conditions apply. | Delivery change until the end of the sentence | Delivery change until the end of the sentence |
| `[trailing off]` | `[trails off]`, `[fading]` | Slows and fades out by the end of the sentence. | I thought we had more time [trailing off] but maybe not. | Delivery change until the end of the sentence | Delivery change until the end of the sentence |

### Timing

| Tag | Also accepted | What it does | Example | Built-in and custom voices | Cloned voices |
|---|---|---|---|---|---|
| `[beat]` | `[continues after a beat]`, `[a beat]` | A short dramatic beat (0.8 s). | And the winner is [beat] you. | Silence of 0.8 s | Silence of 0.8 s |
| `[short pause]` | `[brief pause]`, `[quick pause]` | A brief pause (0.3 s). | First, [short pause] the basics. | Silence of 0.3 s | Silence of 0.3 s |
| `[long pause]` | `[dramatic pause]` | A long pause (1.5 s). | I waited. [long pause] Nothing. | Silence of 1.5 s | Silence of 1.5 s |

### Hesitations (spoken)

| Tag | Also accepted | What it does | Example | Built-in and custom voices | Cloned voices |
|---|---|---|---|---|---|
| `[um]` | `[umm]`, `[uhm]`, `[erm]` | A thinking 'um' before a longer thought. | It's, [um] it's complicated. | Spoken as a natural hesitation | Spoken as a natural hesitation |
| `[uh]` | `[uhh]` | A quick 'uh' before a short word. | We need the, [uh] the blue one. | Spoken as a natural hesitation | Spoken as a natural hesitation |
| `[er]` | - | A British-style 'er'. | It was, [er] Tuesday, I think. | Spoken as a natural hesitation | Spoken as a natural hesitation |
| `[hmm]` | `[hm]`, `[hmmm]` | A thoughtful 'hmm'. | [hmm] Let me think about that. | Spoken as a natural hesitation | Spoken as a natural hesitation |
| `[mm-hmm]` | `[mhm]`, `[mm hmm]` | An agreeing 'mm-hmm'. | [mm-hmm] That's right. | Spoken as a natural hesitation | Spoken as a natural hesitation |
| `[uh-huh]` | `[uh huh]` | A casual 'uh-huh' (cloned voices only). | [uh-huh] Go on. | **No**: it is misheard as other words | Spoken as a natural hesitation |
| `[oh]` | - | A reacting 'oh'. | [oh] I didn't see you there. | Spoken as a natural hesitation | Spoken as a natural hesitation |
| `[ah]` | - | A realising 'ah'. | [ah] Now I get it. | Spoken as a natural hesitation | Spoken as a natural hesitation |
| `[well]` | - | A discourse 'well'. | [well] That depends. | Spoken as a natural hesitation | Spoken as a natural hesitation |
| `[so]` | - | A discourse 'so'. | [so] Here's the plan. | Spoken as a natural hesitation | Spoken as a natural hesitation |
| `[like]` | - | A casual 'like'. | It was, [like] really big. | Spoken as a natural hesitation | Spoken as a natural hesitation |
| `[you know]` | - | A casual 'you know'. | It's [you know] the usual thing. | Spoken as a natural hesitation | Spoken as a natural hesitation |
| `[i mean]` | - | A self-correcting 'I mean'. | It's fine. [i mean] it's not great. | Spoken as a natural hesitation | Spoken as a natural hesitation |

### Next word

| Tag | Also accepted | What it does | Example | Built-in and custom voices | Cloned voices |
|---|---|---|---|---|---|
| `[emphasis]` | `[emphasized]`, `[emphasize]`, `[stress]`, `[stress on next word]`, `[stressed]` | Stresses the next word. | I said [emphasis] tomorrow, not today. | Changes only the next word | Changes only the next word |
| `[stammer]` | `[stammers]`, `[stutter]`, `[stutters]`, `[stuttering]` | Stammers on the next word. | [stammer] I, I didn't do it. | Changes only the next word | Changes only the next word |
| `[drawn out]` | `[drawn-out]`, `[elongate]`, `[drawl]`, `[drags out]` | Draws the next word out. | That was [drawn out] so good. | Changes only the next word | Changes only the next word |

## Tips for natural-sounding speech

- Use few tags. Real conversation has about 6 hesitations per 100 words, but scripted voice-over sounds best far
  below that: around 1 per 100 words.
- Put fillers like `[um]` just before a new point, never inside a name or number, and never two events in a row.
- Add `[breath]` only before longer sentences.
- In the Studio, **Rewrite for speech** has a **Natural speech** option (Off, Subtle, Conversational) that adds a
  few hesitations, breaths and beats for you within these limits. You see the changes before accepting them.
- Captions leave tags out.

## Checking that tags are never read aloud

An optional offline speech recogniser (Parakeet TDT 110M, run in the media engine) lets the test suite transcribe
renders and confirm that no tag word is spoken. Install it with `scripts/setup_media_engine.sh --asr`; it is one model
download and no new Python packages. Without it, those slow tests are skipped.
