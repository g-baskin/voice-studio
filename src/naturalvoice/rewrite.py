"""Magic rewrite: turn written text into text that is easy to *say*.

Built in (no download, no network): rule-based clean-up that fixes what makes speech engines stumble.
Optional smarter rewriting through llm.py (OpenRouter by default, via the OpenAI SDK; also OpenAI, any
OpenAI-compatible server, or a local Ollama chat model) when the user asks for a tone or free-form rewrite.

Rule-based steps (each reported back, so nothing changes silently):
* markdown, URLs, e-mail addresses and stray symbols -> spoken forms
* numbers, money, percentages, ordinals, years, times -> words
* common abbreviations (Dr., vs., etc.) and "&" -> words
* long sentences are split at natural joints so there is room to breathe
* optional contractions for a conversational tone
* optional "natural speech" pass (off by default): a few [um]/[uh] fillers, [breath] and discourse markers
"""

from __future__ import annotations

import random
import re
from typing import Literal

from . import llm

ONES = [
    "zero",
    "one",
    "two",
    "three",
    "four",
    "five",
    "six",
    "seven",
    "eight",
    "nine",
    "ten",
    "eleven",
    "twelve",
    "thirteen",
    "fourteen",
    "fifteen",
    "sixteen",
    "seventeen",
    "eighteen",
    "nineteen",
]
TENS = ["", "", "twenty", "thirty", "forty", "fifty", "sixty", "seventy", "eighty", "ninety"]
SCALES = [(10**9, "billion"), (10**6, "million"), (10**3, "thousand")]
ORD_IRREG = {
    "one": "first",
    "two": "second",
    "three": "third",
    "five": "fifth",
    "eight": "eighth",
    "nine": "ninth",
    "twelve": "twelfth",
}
ABBR = {
    "Dr.": "Doctor",
    "Mr.": "Mister",
    "Mrs.": "Missus",
    "Ms.": "Miss",
    "Prof.": "Professor",
    "St.": "Saint",
    "vs.": "versus",
    "vs": "versus",
    "etc.": "et cetera",
    "e.g.": "for example",
    "i.e.": "that is",
    "approx.": "approximately",
    "Inc.": "Incorporated",
    "Ltd.": "Limited",
    "Co.": "Company",
    "min.": "minutes",
    "hr.": "hours",
    "&": "and",
    "w/": "with",
    "w/o": "without",
}
CONTRACTIONS = [
    (r"\bdo not\b", "don't"),
    (r"\bdoes not\b", "doesn't"),
    (r"\bdid not\b", "didn't"),
    (r"\bis not\b", "isn't"),
    (r"\bare not\b", "aren't"),
    (r"\bcannot\b", "can't"),
    (r"\bwill not\b", "won't"),
    (r"\bI am\b", "I'm"),
    (r"\bit is\b", "it's"),
    (r"\bIt is\b", "It's"),
    (r"\bthat is\b", "that's"),
    (r"\bwe are\b", "we're"),
    (r"\bthey are\b", "they're"),
    (r"\byou are\b", "you're"),
    (r"\bI will\b", "I'll"),
    (r"\byou will\b", "you'll"),
    (r"\bwe will\b", "we'll"),
    (r"\bI have\b", "I've"),
    (r"\bwe have\b", "we've"),
]


def int_to_words(n: int) -> str:
    if n < 0:
        return "minus " + int_to_words(-n)
    if n < 20:
        return ONES[n]
    if n < 100:
        return TENS[n // 10] + ("-" + ONES[n % 10] if n % 10 else "")
    if n < 1000:
        return ONES[n // 100] + " hundred" + (" " + int_to_words(n % 100) if n % 100 else "")
    for size, name in SCALES:
        if n >= size:
            rest = n % size
            return int_to_words(n // size) + " " + name + (" " + int_to_words(rest) if rest else "")
    raise ValueError("unreachable")


def ordinal_words(n: int) -> str:
    words = int_to_words(n)
    parts = re.split(r"([ -])", words)
    last = parts[-1]
    if last in ORD_IRREG:
        last = ORD_IRREG[last]
    elif last.endswith("y"):
        last = last[:-1] + "ieth"
    else:
        last += "th"
    return "".join(parts[:-1]) + last


def year_words(y: int) -> str:
    if 2000 <= y <= 2009:
        return int_to_words(y)
    hi, lo = divmod(y, 100)
    return int_to_words(hi) + " " + ("oh " + ONES[lo] if 0 < lo < 10 else int_to_words(lo) if lo else "hundred")


def _digits(s: str) -> str:
    return " ".join(ONES[int(c)] for c in s)


def _num(m: re.Match) -> str:
    s = m.group(0).replace(",", "")
    if "." in s:
        whole, frac = s.split(".", 1)
        return int_to_words(int(whole or 0)) + " point " + _digits(frac)
    return int_to_words(int(s)) if len(s) <= 12 else _digits(s)


def spell_numbers(text: str) -> str:
    def money(m):
        cur = {"$": ("dollar", "cent"), "£": ("pound", "penny"), "€": ("euro", "cent")}[m.group(1)]
        whole = int(m.group(2).replace(",", ""))
        out = int_to_words(whole) + " " + cur[0] + ("" if whole == 1 else "s")
        if m.group(3):
            c = int(m.group(3)[1:].ljust(2, "0")[:2])
            if c:
                out += (
                    " and "
                    + int_to_words(c)
                    + " "
                    + (cur[1] if c == 1 else ("pence" if cur[1] == "penny" else cur[1] + "s"))
                )
        return out + {
            "k": " thousand",
            "K": " thousand",
            "m": " million",
            "M": " million",
            "b": " billion",
            "B": " billion",
        }.get(m.group(4) or "", "")

    text = re.sub(r"([$£€])(\d[\d,]*)(\.\d+)?([kKmMbB]\b)?", money, text)
    text = re.sub(r"(\d+(?:\.\d+)?)\s?%", lambda m: spell_numbers(m.group(1)) + " percent", text)
    text = re.sub(
        r"\b(\d{1,2}):(\d{2})\s?(am|pm|AM|PM|a\.m\.|p\.m\.)",
        lambda m: (
            int_to_words(int(m.group(1)))
            + (
                " o'clock"
                if m.group(2) == "00"
                else " oh " + ONES[int(m.group(2))]
                if m.group(2)[0] == "0"
                else " " + int_to_words(int(m.group(2)))
            )
            + " "
            + " ".join(m.group(3).lower().replace(".", ""))
        ),
        text,
    )
    text = re.sub(r"\b(\d+)(st|nd|rd|th)\b", lambda m: ordinal_words(int(m.group(1))), text)
    text = re.sub(
        r"\b(1[0-9]{3}|20[0-9]{2})\b(?!\s?(?:people|items|dollars|users|%))",
        lambda m: year_words(int(m.group(1))),
        text,
    )
    return re.sub(r"\d[\d,]*(?:\.\d+)?", _num, text)


def clean_symbols(text: str) -> tuple[str, list[str]]:
    notes = []
    t = text
    t2 = re.sub(r"https?://\S+|www\.\S+", "the link", t)
    if t2 != t:
        notes.append('Replaced links with "the link".')
    t = t2
    t2 = re.sub(r"\b[\w.+-]+@[\w-]+\.[\w.-]+\b", lambda m: m.group(0).replace("@", " at ").replace(".", " dot "), t)
    if t2 != t:
        notes.append("Spelled out e-mail addresses.")
    t = t2
    t2 = re.sub(r"[*_`#>]+", "", t)
    t2 = re.sub(r"^\s*[-•]\s+", "", t2, flags=re.M)
    if t2 != t:
        notes.append("Removed markdown symbols.")
    t = t2
    t = (
        t.replace("\u2014", ", ")
        .replace("\u2013", " to ")
        .replace("\u2026", "...")
        .replace("\u201c", '"')
        .replace("\u201d", '"')
    )
    t = t.replace("\u2019", "'").replace("\u2018", "'")
    return t, notes


def expand_abbreviations(text: str) -> str:
    text = re.sub(r"\bNo\.\s*(?=\d)", "number ", text)  # "No. 5" is a number; "No." alone is just "no"
    for k, v in sorted(ABBR.items(), key=lambda kv: -len(kv[0])):
        pat = r"(?<!\w)" + re.escape(k) + (r"(?!\w)" if k[-1] != "." else "")
        text = re.sub(pat, v, text)
    return text


def split_long(text: str, max_words: int = 24) -> tuple[str, int]:
    out, n = [], 0
    for sent in re.split(r"(?<=[.!?])\s+", text.strip()):
        words = sent.split()
        if len(words) <= max_words:
            out.append(sent)
            continue
        pieces = re.split(r"(?<=,)\s+|\s+(?=(?:and|but|so|because|which|while|although)\b)", sent)
        cur = ""
        for p in pieces:
            if cur and len((cur + " " + p).split()) > max_words:
                out.append(cur.rstrip(",;") + ".")
                cur, n = p[0].upper() + p[1:], n + 1
            else:
                cur = (cur + " " + p).strip()
        out.append(cur)
    return " ".join(out), n


def rule_rewrite(text: str, conversational: bool = False, natural: str = "off", seed: int = 0) -> dict:
    """Deterministic clean-up. Returns {text, notes} (+ changes when natural is subtle|conversational)."""
    if natural not in NATURAL_LEVELS:
        raise ValueError("Natural speech must be off, subtle or conversational.")
    original = text
    notes: list[str] = []
    # Square-bracket tags ([pause 1s], [laugh], ...) are instructions, not prose: park them, restore at the end.
    parked: list[str] = []

    def park(m):
        parked.append(m.group(0))
        return chr(0xE100 + len(parked) - 1)  # one private-use character per tag: no digits to be spelled out

    text = re.sub(r"\[[^\[\]\n]{1,40}\]", park, text)
    t, n = clean_symbols(text)
    notes += n
    t2 = expand_abbreviations(t)
    if t2 != t:
        notes.append("Expanded abbreviations.")
    t = t2
    t2 = spell_numbers(t)
    if t2 != t:
        notes.append("Wrote numbers, money, percentages, dates and times as words.")
    t = t2
    if conversational:
        for pat, rep in CONTRACTIONS:
            t = re.sub(pat, rep, t)
        notes.append("Used contractions for a conversational tone.")
    t, split = split_long(t)
    if split:
        notes.append(f"Split {split} long sentence{'s' if split != 1 else ''} at natural breaks.")
    t = re.sub(r"[ \t]+", " ", t)
    t = re.sub(r"\s+([,.;:!?])", r"\1", t).strip()
    t = re.sub("[\ue100-\uf8ff]", lambda m: parked[ord(m.group(0)) - 0xE100], t)
    changes: list[dict] = []
    if natural != "off":
        nat = naturalize(t, natural, seed)  # type: ignore[arg-type]
        t, changes = nat["text"], nat["changes"]
        if changes:
            notes.append(f"Added {len(changes)} natural speech touch{'es' if len(changes) != 1 else ''} ({natural}).")
    if t == original.strip() and not notes:
        notes.append("Nothing needed fixing.")
    out: dict[str, object] = {"text": t, "notes": notes, "engine": "built-in rules"}
    if natural != "off":
        out["changes"] = changes
    return out


# ---------------------------------------------------------------- natural speech pass

# Canonical tag spellings (research §4). Kept as strings here: this module does not import speech_tags.
UM, UH, BREATH, BEAT = "[um]", "[uh]", "[breath]", "[beat]"
NATURAL_LEVELS = ("off", "subtle", "conversational")
FILLERS_PER_WORD = {"subtle": 0.01, "conversational": 0.03}  # research §2: VO stays far below ~6/100 disfluencies
DISCOURSE_MARKERS = ("well,", "so,", "you know,")
# Words that may be lower-cased after a sentence-initial discourse marker ("So, the plan..."); never names.
_LOWERABLE = set(
    "the this that these those it its we you they there here a an our my your their what how when now then if "
    "and but or once today every each most some many all".split()
)
NATURAL_LLM_TAGS = {
    "subtle": [UM, UH, BREATH, BEAT],
    "conversational": [UM, UH, BREATH, BEAT, "[chuckle]", "[sigh]"],
}
_TAG = re.compile(r"\[[^\[\]\n]{1,40}\]")
_TOKEN = re.compile(r"\[[^\[\]\n]{1,40}\]|[^\s\[]+|\[")
_MIN_GAP = 6  # words between inserted events


def naturalize(text: str, level: Literal["subtle", "conversational"] = "subtle", seed: int = 0) -> dict:
    """Insert a few natural hesitations into finished speech text. Deterministic for a given seed.

    Fillers go only at a sentence or clause boundary, before a new point (um before a long upcoming phrase, uh
    before a short one), never in the first two words, inside quotes, between parts of a name or number, or
    next to an existing [tag]. [breath] only at paragraph starts or before sentences longer than 25 words.
    Returns {text, changes:[{index, tag, before, reason}]} where index is the word position.
    """
    if level not in FILLERS_PER_WORD:
        raise ValueError("Level must be subtle or conversational.")
    toks = [(m.start(), m.group(0)) for m in _TOKEN.finditer(text)]
    words = [i for i, (_, tk) in enumerate(toks) if not _TAG.fullmatch(tk)]
    n_words = len(words)
    budget = int(n_words * FILLERS_PER_WORD[level])
    breath_budget = max(1, n_words // 100)
    rng = random.Random(seed)

    in_quote = False
    cands: list[tuple[int, int, str, float, int]] = []  # (word_no, token_index, kind, weight, upcoming words)
    for w, i in enumerate(words):
        pos, tk = toks[i]
        prev = toks[i - 1][1] if i else ""
        quote_before = in_quote
        in_quote ^= tk.count('"') % 2 == 1
        if w < 2 or quote_before or tk.startswith('"') or _TAG.fullmatch(prev):
            continue
        para = bool(re.search(r"\n\s*\n\s*$", text[:pos]))
        sent = prev[-1:] in ".!?" or prev.endswith(('."', '!"', '?"'))
        clause = prev[-1:] in ",;:"
        if not (para or sent or clause):
            continue
        if (
            clause
            and (
                (prev[:1].isupper() and tk[:1].isupper())  # "Paris, France"
                or (prev[-2:-1].isdigit() and tk[:1].isdigit())  # "1, 200"
            )
        ):
            continue
        rest = words[w:]
        upto = 0  # words to the next clause/sentence end, and to the sentence end
        for j in rest:
            upto += 1
            if toks[j][1][-1:] in ",;:.!?":
                break
        sent_len = 0
        for j in rest:
            sent_len += 1
            if toks[j][1][-1:] in ".!?":
                break
        if para or (sent and sent_len > 25):
            cands.append((w, i, "breath", 3.0, upto))
        cands.append((w, i, "filler", 4.5 if (sent or para) else 1.0, upto))

    chosen: list[tuple[int, int, str, float, int]] = []
    nb = nf = 0
    pool = list(cands)
    while pool and (nf < budget or nb < breath_budget):
        pool = [
            c
            for c in pool
            if ((c[2] == "filler" and nf < budget) or (c[2] == "breath" and nb < breath_budget))
            and all(abs(c[0] - d[0]) >= _MIN_GAP for d in chosen)
        ]
        if not pool:
            break
        c = rng.choices(pool, weights=[c[3] for c in pool])[0]
        pool.remove(c)
        chosen.append(c)
        if c[2] == "breath":
            nb += 1
        else:
            nf += 1

    edits: list[tuple[int, int, str, dict]] = []  # (pos, chars replaced, inserted text, change)
    for c in sorted(chosen):
        w, i, kind = c[0], c[1], c[2]
        pos, tk = toks[i]
        if kind == "breath":
            edits.append((pos, 0, BREATH + " ", _change(w, BREATH, tk, "breath before a long stretch of speech")))
            continue
        if level == "conversational" and rng.random() < 0.3:
            marker = rng.choice(DISCOURSE_MARKERS)
            sent_start = c[3] > 1
            change = _change(w, marker.rstrip(","), tk, "discourse marker before a new point")
            if not sent_start:
                edits.append((pos, 0, marker + " ", change))
                continue
            if tk.rstrip(",.;:!?").lower() in _LOWERABLE:
                edits.append((pos, 1, marker[:1].upper() + marker[1:] + " " + tk[:1].lower(), change))
                continue
        tag, reason = (UM, "um before a longer upcoming phrase") if c[4] >= 6 else (UH, "uh before a short phrase")
        edits.append((pos, 0, tag + " ", _change(w, tag, tk, reason)))

    out, last = [], 0
    for pos, n, ins, _ in edits:
        out += [text[last:pos], ins]
        last = pos + n
    out.append(text[last:])
    return {"text": "".join(out), "changes": [e[3] for e in edits]}


def _change(index: int, tag: str, before: str, reason: str) -> dict:
    return {"index": index, "tag": tag, "before": before, "reason": reason}


def strip_unlisted_tags(original: str, out: str, allowed: list[str]) -> tuple[str, list[str]]:
    """Remove [tags] a language model added that are neither in the original text nor on the allow-list."""
    keep = {t.lower() for t in _TAG.findall(original)} | {t.lower() for t in allowed}
    removed: list[str] = []

    def fix(m: re.Match) -> str:
        if m.group(0).lower() in keep or re.fullmatch(r"\[(pause [\d.]+m?s|break)\]", m.group(0).lower()):
            return m.group(0)
        removed.append(m.group(0))
        return ""

    cleaned = re.sub(r"[ \t]{2,}", " ", _TAG.sub(fix, out)).strip()
    return cleaned, removed


# ---------------------------------------------------------------- optional smarter rewrite

TONES = {
    "natural": "Make it sound like natural, relaxed speech.",
    "energetic": "Make it upbeat and punchy.",
    "warm": "Make it warm and reassuring.",
    "professional": "Make it clear, confident and professional.",
    "shorter": "Make it about 30% shorter without losing the key points.",
}


def llm_available() -> dict:
    """Kept for the rest of the app; the real logic lives in llm.py (OpenAI SDK, OpenRouter by default)."""
    st = llm.status()
    return {"available": st["available"], "via": st["via"]}


def chat(system: str, user: str, temperature: float = 0.4, timeout: float = 90) -> str:
    return llm.chat(system, user, temperature, timeout)


def llm_rewrite(text: str, tone: str = "natural", instruction: str = "", natural: str = "off") -> dict:
    """Ask a language model to rewrite for speech. Raises RuntimeError with a plain message if none is set up."""
    if tone not in TONES:
        raise ValueError("Unknown tone.")
    if natural not in NATURAL_LEVELS:
        raise ValueError("Natural speech must be off, subtle or conversational.")
    allowed = NATURAL_LLM_TAGS.get(natural, [])
    natural_rule = (
        f"You may add a few natural speech tags, using ONLY these exact tags: {' '.join(allowed)}. Use them "
        + (
            "very sparingly: at most one per hundred words"
            if natural == "subtle"
            else "sparingly: at most three per hundred words"
        )
        + ", only before a new point or sentence, never inside a name, number or quote, and never two in a row. "
        + (
            "You may also start the odd clause with 'well,', 'so,' or 'you know,'. "
            if natural == "conversational"
            else ""
        )
        if allowed
        else ""
    )
    system = (
        "You rewrite text so it reads well when spoken aloud by a voice actor. Keep the meaning and every fact. "
        "Write numbers and symbols as words. Do not add stage directions, markdown or quotes. Keep tags "
        "in square brackets such as [pause 1s] or [laugh] exactly as written. Reply with only the rewritten text. "
        + TONES[tone]
        + (" " + natural_rule if natural_rule else "")
        + (" Extra direction: " + instruction.strip()[:300] if instruction.strip() else "")
    )
    out = chat(system, text)
    notes = [f"Rewritten for a {tone} tone by a language model. Read it before using it."]
    out, removed = strip_unlisted_tags(text, out, allowed)
    if removed:
        notes.append("Removed tags the model invented: " + " ".join(sorted(set(removed))) + ".")
    return {
        "text": out,
        "notes": notes,
        "engine": "language model",
    }
