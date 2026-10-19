"""Speech tag library: every inline [tag] a script can use, how each voice kind performs it, and the parser.

A tag is performed, never read aloud. Tags a voice cannot perform are removed with a warning.

Syntax (square brackets, case-insensitive, aliases normalised to one canonical id):
- point tags act where they sit: sounds, hesitations, timing (`[pause 1.5s]`, `[break]`, `[beat]`).
- delivery tags apply from the tag to the end of the sentence, until `[/tag]`, or until `[normal]`;
  several can stack (`[nervous] [whisper]`).
- next-word tags (`[emphasis]`, `[stammer]`, `[drawn out]`) change only the next word.

Voice kinds: "stock" and "custom" voices are Kokoro; "clone" voices are Chatterbox reference recordings.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from typing import Literal

CATALOG_VERSION = 2
VoiceKind = Literal["stock", "custom", "clone"]
Category = Literal["sound", "delivery", "timing", "hesitation", "word"]
Scope = Literal["point", "span", "next-word"]

TAG = re.compile(r"\[([^\[\]\n]{1,40})\]")
PAUSE_TAG = re.compile(r"^pause\s+(\d+(?:\.\d+)?)\s*(s|sec|ms)?$", re.I)
BREAK_SECONDS = 1.2
SENTENCE_END = re.compile(r"[.!?]+[\"')\]]*(?=\s|$)")
WORD = re.compile(r"^(\s*)([\w'’-]+)(.*)$", re.S)

# Native Chatterbox-Turbo event tokens (clone.EMOTION_TAGS without brackets).
CLONE_TOKENS = ("clear throat", "sigh", "shush", "cough", "groan", "sniff", "gasp", "chuckle", "laugh")
# Kokoro mispronounces "hmm" as "hem"; speak it from phonemes (merged into the line's dictionary).
FILLER_PHONEMES = {"hmm": "/hˈəm/"}


@dataclass(frozen=True)
class Tag:
    id: str
    label: str
    category: Category
    description: str
    example: str
    aliases: tuple[str, ...] = ()
    scope: Scope = "point"
    style: dict = field(default_factory=dict)  # delivery / next-word style (all voices)
    clone_token: str = ""  # native Chatterbox token performing this sound
    breath: str = ""  # synthesised breath kind for any voice
    spoken: str = ""  # hesitation spoken as words
    stock_spoken: bool = True  # False: the spoken form fails on Kokoro (heard as other words)
    seconds: float = 0.0  # timing tags


def _d(speed=1.0, pitch=0.0, gain=0.0, eq=(), pause=1.0, **extra) -> dict:
    return {"speed": speed, "pitch": pitch, "gain": gain, "eq": list(eq), "pause": pause, **extra}


_TAGS: list[Tag] = [
    # ---- sounds: native on cloned voices; on stock/custom voices performed by a matching cloned version
    Tag(
        "laugh",
        "Laugh",
        "sound",
        "A short, open laugh.",
        "That's the best news all week. [laugh] I mean it.",
        ("laughs", "laughing", "laughter", "big laugh"),
        clone_token="laugh",
    ),
    Tag(
        "chuckle",
        "Chuckle",
        "sound",
        "A quiet, amused chuckle.",
        "Well, [chuckle] that didn't go to plan.",
        ("chuckles", "chuckling"),
        clone_token="chuckle",
    ),
    Tag(
        "giggle",
        "Giggle",
        "sound",
        "A light giggle (performed as a soft chuckle).",
        "Stop it, [giggle] you're terrible.",
        ("giggles", "giggling", "snicker", "snickers"),
        clone_token="chuckle",
    ),
    Tag(
        "sigh",
        "Sigh",
        "sound",
        "An audible, weary sigh.",
        "[sigh] Fine. Let's do it again.",
        ("sighs", "sighing"),
        clone_token="sigh",
    ),
    Tag(
        "gasp",
        "Gasp",
        "sound",
        "A sharp, surprised intake of breath.",
        "[gasp] You found it!",
        ("gasps", "gasping"),
        clone_token="gasp",
    ),
    Tag(
        "cough",
        "Cough",
        "sound",
        "A single cough.",
        "Excuse me. [cough] Where was I?",
        ("coughs", "coughing"),
        clone_token="cough",
    ),
    Tag(
        "clear throat",
        "Clear throat",
        "sound",
        "Clearing the throat before speaking.",
        "[clear throat] Can I have everyone's attention?",
        ("clears throat", "clearing throat", "ahem", "throat clear"),
        clone_token="clear throat",
    ),
    Tag(
        "sniff",
        "Sniff",
        "sound",
        "A short sniff.",
        "[sniff] Something smells good in here.",
        ("sniffs", "sniffle", "sniffles", "sniffing"),
        clone_token="sniff",
    ),
    Tag(
        "groan",
        "Groan",
        "sound",
        "A frustrated groan.",
        "[groan] Not another meeting.",
        ("groans", "groaning", "ugh"),
        clone_token="groan",
    ),
    Tag(
        "shush",
        "Shush",
        "sound",
        "A hushing 'shh'.",
        "[shush] The baby's asleep.",
        ("shh", "shhh", "hush", "shushes"),
        clone_token="shush",
    ),
    Tag(
        "breath",
        "Breath",
        "sound",
        "A natural breath before speaking.",
        "[breath] Here's what happened next.",
        ("breathes", "breathing", "takes a breath"),
        breath="breath",
    ),
    Tag(
        "inhale",
        "Inhale",
        "sound",
        "A deeper in-breath.",
        "[inhale] Okay. I'm ready.",
        ("inhales", "breathes in", "deep breath"),
        breath="inhale",
    ),
    Tag(
        "exhale",
        "Exhale",
        "sound",
        "A relieved out-breath.",
        "We made it. [exhale] Finally.",
        ("exhales", "breathes out"),
        breath="exhale",
    ),
    # ---- delivery (span): Kokoro and cloned voices, applied as prosody and processing
    Tag(
        "whisper",
        "Whisper",
        "delivery",
        "Whispered: breathy, unvoiced and close.",
        "[whisper] Don't tell anyone. Okay?",
        ("whispers", "whispering"),
        "span",
        _d(0.95, 0, -3, whisper=True),
    ),
    Tag(
        "shout",
        "Shout",
        "delivery",
        "Projected and loud, higher and brighter.",
        "[shout] Everybody out, now!",
        ("shouts", "shouting", "yelling", "yells"),
        "span",
        _d(1.05, 1.5, 4, [("peak", 3000, 3.0)], 0.8),
    ),
    Tag(
        "excited",
        "Excited",
        "delivery",
        "Faster, higher and brighter.",
        "[excited] We actually won!",
        ("enthusiastic", "thrilled"),
        "span",
        _d(1.12, 1.0, 1.5, [("peak", 3500, 2.5)], 0.7),
    ),
    Tag(
        "happy",
        "Happy",
        "delivery",
        "Light and smiling.",
        "[happy] It's so good to see you.",
        ("cheerful", "joyful", "joyfully"),
        "span",
        _d(1.05, 0.8, 1.0, [("peak", 3000, 1.5)], 0.9),
    ),
    Tag(
        "sad",
        "Sad",
        "delivery",
        "Slower, lower and quieter.",
        "[sad] I really thought it would work.",
        ("sadly", "sorrowful", "melancholy"),
        "span",
        _d(0.9, -0.8, -2.5, [("highshelf", 6000, -2.0)], 1.25),
    ),
    Tag(
        "angry",
        "Angry",
        "delivery",
        "Clipped, louder and harder.",
        "[angry] I told you twice already.",
        ("angrily", "frustrated", "annoyed"),
        "span",
        _d(1.06, -0.3, 3, [("peak", 2500, 3.0)], 0.75),
    ),
    Tag(
        "calm",
        "Calm",
        "delivery",
        "Slow, even and soft.",
        "[calm] Take a breath. You're doing fine.",
        ("calmly", "soothing", "gently"),
        "span",
        _d(0.9, -0.3, -1.5, [("highshelf", 6000, -2.0)], 1.3),
    ),
    Tag(
        "serious",
        "Serious",
        "delivery",
        "Lower and measured.",
        "[serious] This matters more than you think.",
        ("stern", "serious tone", "gravely"),
        "span",
        _d(0.95, -1.0, 0, [("lowshelf", 150, 1.5)], 1.15),
    ),
    Tag(
        "warm",
        "Warm",
        "delivery",
        "Friendly, fuller and softer on top.",
        "[warm] Thanks for being here with us.",
        ("friendly", "kindly"),
        "span",
        _d(0.95, -0.5, 0, [("lowshelf", 220, 2.5), ("highshelf", 8000, -1.5)], 1.1),
    ),
    Tag(
        "nervous",
        "Nervous",
        "delivery",
        "Hurried, higher and a little quieter.",
        "[nervous] I'm not sure this is going to work.",
        ("anxious", "timid", "timidly", "hesitant", "hesitantly"),
        "span",
        _d(1.07, 0.6, -1.5, pause=0.85),
    ),
    Tag(
        "sarcastic",
        "Sarcastic",
        "delivery",
        "Dry and slow (an approximation: pitch contour is not changed).",
        "[sarcastic] Oh, great. Another update.",
        ("dry", "deadpan", "flatly", "sarcastically"),
        "span",
        _d(0.93, -0.6, -0.5, pause=1.15),
    ),
    Tag(
        "dramatic",
        "Dramatic",
        "delivery",
        "Slower with longer pauses and more weight.",
        "[dramatic] And then, everything changed.",
        ("dramatic tone", "dramatically"),
        "span",
        _d(0.88, -0.5, 1.0, [("lowshelf", 180, 2.0)], 1.5),
    ),
    Tag(
        "mysterious",
        "Mysterious",
        "delivery",
        "Low, slow and hushed.",
        "[mysterious] Nobody knows where it came from.",
        ("suspicious", "suspicious tone", "secretive"),
        "span",
        _d(0.9, -0.8, -2.5, [("highshelf", 6000, -2.5)], 1.3),
    ),
    Tag(
        "surprised",
        "Surprised",
        "delivery",
        "Higher and quicker.",
        "[surprised] Wait, you're here already?",
        ("astonished", "shocked"),
        "span",
        _d(1.06, 1.3, 1.0, pause=0.85),
    ),
    Tag(
        "fearful",
        "Fearful",
        "delivery",
        "Quiet, higher and rushed.",
        "[fearful] Did you hear that?",
        ("fear", "scared", "afraid", "frightened"),
        "span",
        _d(1.08, 0.8, -2.5, [("highshelf", 6000, -1.5)], 0.85),
    ),
    Tag(
        "crying",
        "Tearful",
        "delivery",
        "Low, slow and unsteady (an approximation).",
        "[crying] I just miss them so much.",
        ("tearful", "tearfully", "sobbing"),
        "span",
        _d(0.88, -0.6, -3, [("highshelf", 5000, -3.0)], 1.35),
    ),
    Tag(
        "questioning",
        "Questioning",
        "delivery",
        "Lighter and slightly raised.",
        "[questioning] You're sure about that?",
        ("curious", "curiously", "puzzled"),
        "span",
        _d(1.0, 0.7, 0),
    ),
    Tag(
        "narration",
        "Narration",
        "delivery",
        "Even, unhurried storytelling.",
        "[narration] The town had been quiet for years.",
        ("narrator", "storytelling"),
        "span",
        _d(0.96, -0.2, 0, pause=1.15),
    ),
    Tag(
        "advertisement",
        "Ad read",
        "delivery",
        "Bright, punchy and upbeat.",
        "[advertisement] Order today and save twenty percent.",
        ("ad read", "commercial", "promo"),
        "span",
        _d(1.08, 0.5, 2.0, [("peak", 3000, 2.0)], 0.75),
    ),
    Tag(
        "softly",
        "Softly",
        "delivery",
        "Quieter and gentler.",
        "[softly] Goodnight, little one.",
        ("quietly", "soft"),
        "span",
        _d(0.95, 0, -4, [("highshelf", 5000, -3.0)], 1.15),
    ),
    Tag(
        "loudly",
        "Loudly",
        "delivery",
        "Louder and more projected.",
        "[loudly] Can everyone hear me at the back?",
        ("loud", "projecting"),
        "span",
        _d(1.0, 0.5, 4, [("peak", 3000, 2.0)]),
    ),
    Tag(
        "slowly",
        "Slowly",
        "delivery",
        "Noticeably slower.",
        "[slowly] Read the instructions carefully.",
        ("slows down", "deliberate", "deliberately", "slower"),
        "span",
        _d(0.82, 0, 0, pause=1.3),
    ),
    Tag(
        "quickly",
        "Quickly",
        "delivery",
        "Noticeably faster with shorter pauses.",
        "[quickly] Terms and conditions apply.",
        ("rushed", "rapid-fire", "fast", "faster", "hurried"),
        "span",
        _d(1.2, 0, 0, pause=0.6),
    ),
    Tag(
        "trailing off",
        "Trailing off",
        "delivery",
        "Slows and fades out by the end of the sentence.",
        "I thought we had more time [trailing off] but maybe not.",
        ("trails off", "fading"),
        "span",
        _d(0.92, -0.3, -1.0, fade_out=True),
    ),
    # ---- timing
    Tag(
        "beat",
        "Beat",
        "timing",
        "A short dramatic beat (0.8 s).",
        "And the winner is [beat] you.",
        ("continues after a beat", "a beat"),
        seconds=0.8,
    ),
    Tag(
        "short pause",
        "Short pause",
        "timing",
        "A brief pause (0.3 s).",
        "First, [short pause] the basics.",
        ("brief pause", "quick pause"),
        seconds=0.3,
    ),
    Tag(
        "long pause",
        "Long pause",
        "timing",
        "A long pause (1.5 s).",
        "I waited. [long pause] Nothing.",
        ("dramatic pause",),
        seconds=1.5,
    ),
    # ---- hesitations: spoken as words with a natural comma pause
    Tag(
        "um",
        "Um",
        "hesitation",
        "A thinking 'um' before a longer thought.",
        "It's, [um] it's complicated.",
        ("umm", "uhm", "erm"),
        spoken="um,",
    ),
    Tag(
        "uh",
        "Uh",
        "hesitation",
        "A quick 'uh' before a short word.",
        "We need the, [uh] the blue one.",
        ("uhh",),
        spoken="uh...",
    ),
    Tag("er", "Er", "hesitation", "A British-style 'er'.", "It was, [er] Tuesday, I think.", (), spoken="erm,"),
    Tag(
        "hmm",
        "Hmm",
        "hesitation",
        "A thoughtful 'hmm'.",
        "[hmm] Let me think about that.",
        ("hm", "hmmm"),
        spoken="hmm,",
    ),
    Tag(
        "mm-hmm",
        "Mm-hmm",
        "hesitation",
        "An agreeing 'mm-hmm'.",
        "[mm-hmm] That's right.",
        ("mhm", "mm hmm"),
        spoken="mm-hmm,",
    ),
    Tag(
        "uh-huh",
        "Uh-huh",
        "hesitation",
        "A casual 'uh-huh' (cloned voices only).",
        "[uh-huh] Go on.",
        ("uh huh",),
        spoken="uh-huh,",
        stock_spoken=False,
    ),
    Tag("oh", "Oh", "hesitation", "A reacting 'oh'.", "[oh] I didn't see you there.", (), spoken="oh,"),
    Tag("ah", "Ah", "hesitation", "A realising 'ah'.", "[ah] Now I get it.", (), spoken="ah,"),
    Tag("well", "Well", "hesitation", "A discourse 'well'.", "[well] That depends.", (), spoken="well,"),
    Tag("so", "So", "hesitation", "A discourse 'so'.", "[so] Here's the plan.", (), spoken="so,"),
    Tag("like", "Like", "hesitation", "A casual 'like'.", "It was, [like] really big.", (), spoken="like,"),
    Tag(
        "you know",
        "You know",
        "hesitation",
        "A casual 'you know'.",
        "It's [you know] the usual thing.",
        (),
        spoken="you know,",
    ),
    Tag(
        "i mean",
        "I mean",
        "hesitation",
        "A self-correcting 'I mean'.",
        "It's fine. [i mean] it's not great.",
        (),
        spoken="I mean,",
    ),
    # ---- next word
    Tag(
        "emphasis",
        "Emphasis",
        "word",
        "Stresses the next word.",
        "I said [emphasis] tomorrow, not today.",
        ("emphasized", "emphasize", "stress", "stress on next word", "stressed"),
        "next-word",
        _d(0.88, 1.2, 3.0),
    ),
    Tag(
        "stammer",
        "Stammer",
        "word",
        "Stammers on the next word.",
        "[stammer] I, I didn't do it.",
        ("stammers", "stutter", "stutters", "stuttering"),
        "next-word",
        {"stammer": True},
    ),
    Tag(
        "drawn out",
        "Drawn out",
        "word",
        "Draws the next word out.",
        "That was [drawn out] so good.",
        ("drawn-out", "elongate", "drawl", "drags out"),
        "next-word",
        {"stretch": 1.6},
    ),
]

TAGS: dict[str, Tag] = {t.id: t for t in _TAGS}
ALIASES: dict[str, str] = {}
for _t in _TAGS:
    for _name in (_t.id, *_t.aliases):
        _key = re.sub(r"[\s_]+", " ", _name.strip().lower())
        assert _key not in ALIASES, f"duplicate tag name {_key}"
        ALIASES[_key] = _t.id
RESET = {"normal", "neutral", "reset", "default"}


def normalise(body: str) -> str:
    return re.sub(r"[\s_]+", " ", body.strip().lower())


def resolve(body: str) -> str | None:
    """Canonical tag id for a tag body (without brackets), or None."""
    return ALIASES.get(normalise(body))


def voice_kind(voice_id: str) -> VoiceKind:
    return "clone" if voice_id.startswith("clone:") else "custom" if voice_id.startswith("custom:") else "stock"


def support(
    tag: Tag, kind: VoiceKind, clone_tokens: set[str] | frozenset = frozenset(CLONE_TOKENS)
) -> tuple[bool, str]:
    """(available, how) for one tag on one voice kind."""
    if tag.category == "sound":
        if tag.breath:
            return True, "Synthesised breath, level-matched to the voice"
        if kind == "clone":
            if tag.clone_token in clone_tokens:
                return True, "Native cloned-voice sound"
            return False, "Not available: the cloning engine doesn't list this sound"
        if tag.clone_token not in clone_tokens:
            return False, "Needs the optional cloning engine (scripts/setup_clone_engine.sh)"
        return True, "Performed by a matching cloned version of this voice (first use takes about 30-50 s)"
    if tag.category == "hesitation":
        if kind != "clone" and not tag.stock_spoken:
            return False, "Not available for this voice: it is misheard as other words"
        return True, "Spoken as a natural hesitation"
    if tag.category == "timing":
        return True, f"Silence of {tag.seconds:g} s"
    if tag.category == "word":
        return True, "Changes only the next word"
    approx = " (an approximation)" if "approximation" in tag.description else ""
    return True, f"Delivery change until the end of the sentence{approx}"


def catalog(voice_id: str = "af_heart", clone_tokens: set[str] | frozenset = frozenset(CLONE_TOKENS)) -> dict:
    kind = voice_kind(voice_id)
    tags = []
    for t in _TAGS:
        ok, how = support(t, kind, clone_tokens)
        tags.append(
            {
                "id": t.id,
                "label": t.label,
                "category": t.category,
                "aliases": list(t.aliases),
                "scope": t.scope,
                "description": t.description,
                "example": t.example,
                "available": ok,
                "how": how,
            }
        )
    return {
        "version": CATALOG_VERSION,
        "voice": voice_id,
        "syntax": {
            "point": "Sounds, hesitations and timing act where they sit: [laugh], [um], [beat], [pause 1.5s], [break].",
            "span": "Delivery tags last until the end of the sentence, until [/tag], or until [normal]. They stack.",
            "next-word": "[emphasis], [stammer] and [drawn out] change only the next word.",
            "unknown": "Unknown or unavailable tags are removed with a warning; tags are never read aloud.",
        },
        "tags": tags,
    }


# --------------------------------------------------------------------------- parser
Style = dict
Segment = tuple  # ("text", str, Style) | ("pause", float) | ("sound", tag_id, Style)


def combine(styles: list[dict]) -> Style:
    out: Style = {"speed": 1.0, "pitch": 0.0, "gain": 0.0, "eq": [], "pause": 1.0}
    for s in styles:
        out["speed"] *= s.get("speed", 1.0)
        out["pitch"] += s.get("pitch", 0.0)
        out["gain"] += s.get("gain", 0.0)
        out["eq"] = out["eq"] + list(s.get("eq", []))
        out["pause"] *= s.get("pause", 1.0)
        for flag in ("whisper", "fade_out", "stammer"):
            if s.get(flag):
                out[flag] = True
        if s.get("stretch"):
            out["stretch"] = out.get("stretch", 1.0) * s["stretch"]
    out["speed"] = round(min(max(out["speed"], 0.6), 1.6), 4)
    out["pitch"] = round(min(max(out["pitch"], -4.0), 4.0), 3)
    out["gain"] = round(min(max(out["gain"], -12.0), 8.0), 2)
    return out


def is_plain(style: Style) -> bool:
    return style == combine([])


def stammer_word(word: str) -> str:
    """'really' -> 're- re- really'; 'I' -> 'I- I- I'."""
    m = re.match(r"^([^aeiouy]*[aeiouy]?)", word, re.I)
    head = (m.group(1) if m else "") or word[:1]
    return f"{head}- {head}- {word}"


def parse_tagged(
    text: str, kind: VoiceKind = "stock", clone_tokens: set[str] | frozenset = frozenset(CLONE_TOKENS)
) -> tuple[list[Segment], list[str]]:
    """Split a line into segments. Tags are never left in spoken text, except native clone tokens
    for clone voices, which stay inline (as "[laugh]") so the clone engine performs them in context."""
    segs: list[Segment] = []
    warnings: list[str] = []
    spans: list[str] = []  # active delivery tag ids, in order
    pending: list[str] = []  # next-word tag ids

    def style() -> Style:
        return combine([TAGS[s].style for s in spans])

    def emit_text(chunk: str) -> None:
        nonlocal spans
        pos = 0
        while pos < len(chunk):
            m = SENTENCE_END.search(chunk, pos)
            end = m.end() if m else len(chunk)
            piece = chunk[pos:end]
            while pending and piece.strip():
                wm = WORD.match(piece)
                if not wm:
                    break
                lead, word, rest = wm.groups()
                tags = [TAGS[p] for p in pending]
                pending.clear()
                wstyle = combine([TAGS[s].style for s in spans] + [t.style for t in tags])
                spoken = stammer_word(word) if wstyle.pop("stammer", False) else word
                add_text(lead, style())
                add_text(spoken, wstyle)
                piece = rest
            add_text(piece, style())
            if m:
                spans = []  # delivery lasts to the end of the sentence
            pos = end

    def add_text(s: str, st: Style) -> None:
        if not s:
            return
        if segs and segs[-1][0] == "text" and segs[-1][2] == st:
            segs[-1] = ("text", segs[-1][1] + s, st)
        else:
            segs.append(("text", s, st))

    pos = 0
    for m in TAG.finditer(text):
        emit_text(text[pos : m.start()])
        pos = m.end()
        body = m.group(1).strip()
        pm = PAUSE_TAG.match(body)
        if pm:
            sec = float(pm.group(1)) / (1000 if (pm.group(2) or "").lower() == "ms" else 1)
            if not 0.1 <= sec <= 10:
                warnings.append(f"[{body}] is outside 0.1-10 s; used {min(max(sec, 0.1), 10):g} s.")
                sec = min(max(sec, 0.1), 10.0)
            segs.append(("pause", sec))
            continue
        low = normalise(body)
        if low == "break":
            segs.append(("pause", BREAK_SECONDS))
            continue
        if low in RESET:
            spans = []
            continue
        if low.startswith("/"):
            tid = resolve(low[1:])
            if tid in spans:
                spans.remove(tid)
            continue
        tid = resolve(body)
        if tid is None:
            warnings.append(f"Unknown tag [{body}] was removed. Open the tag list to see what's available.")
            continue
        tag = TAGS[tid]
        ok, how = support(tag, kind, clone_tokens)
        if not ok:
            warnings.append(f"[{body}] was removed: {how[0].lower() + how[1:]}.")
            continue
        if tag.scope == "span":
            if tid not in spans:
                spans.append(tid)
        elif tag.scope == "next-word":
            pending.append(tid)
        elif tag.category == "timing":
            segs.append(("pause", tag.seconds))
        elif tag.category == "hesitation":
            spoken = tag.spoken
            prev = "".join(s[1] for s in segs if s[0] == "text").rstrip()
            if not prev or prev[-1] in ".!?":
                spoken = spoken[0].upper() + spoken[1:]
            add_text(" " + spoken + " ", style())
        elif tag.category == "sound":
            if kind == "clone" and tag.clone_token:
                add_text(f" [{tag.clone_token}] ", style())
            else:
                segs.append(("sound", tid, style()))
    emit_text(text[pos:])
    if pending:
        warnings.append("A word tag at the end of the line had no word after it and was ignored.")
    out: list[Segment] = []
    for s in segs:  # tidy whitespace and drop empty text
        if s[0] == "text":
            t = re.sub(r"[ \t]+", " ", s[1])
            if not t.strip():
                continue
            if out and out[-1][0] == "text" and out[-1][2] == s[2]:
                out[-1] = ("text", out[-1][1] + t, s[2])
                continue
            out.append(("text", t, s[2]))
        else:
            out.append(s)
    return out, warnings


def strip_tags(text: str) -> tuple[str, list[str]]:
    """For engines without tag support (cloud APIs): remove every [tag], keeping words."""
    removed = [m.group(0) for m in TAG.finditer(text)]
    return re.sub(r"\s{2,}", " ", TAG.sub(" ", text)).strip(), removed
