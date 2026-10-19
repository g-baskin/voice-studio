"""Speech tag parser and catalog; slow tests prove tags are performed, never read aloud."""

from __future__ import annotations

import re

import numpy as np
import pytest

from naturalvoice import speech_tags as stg
from naturalvoice import studio as st

ALL = frozenset(stg.CLONE_TOKENS)


def text_of(segs) -> str:
    return "".join(s[1] for s in segs if s[0] == "text")


def test_aliases_and_case():
    for body in ("Whispers", "  WHISPERING ", "whisper"):
        assert stg.resolve(body) == "whisper"
    assert stg.resolve("clears_throat") == "clear throat"
    assert stg.resolve("nope") is None


def test_span_is_sentence_scoped_and_closable():
    segs, w = stg.parse_tagged("[whisper] Quiet now. Loud again.")
    assert w == []
    texts = [s for s in segs if s[0] == "text"]
    assert texts[0][2].get("whisper") and "Quiet now." in texts[0][1]
    assert not texts[-1][2].get("whisper") and "Loud again." in texts[-1][1]
    segs, _ = stg.parse_tagged("[sad] one two [/sad] three")
    assert stg.is_plain([s for s in segs if s[0] == "text"][-1][2])
    segs, _ = stg.parse_tagged("[shout] one [normal] two")
    assert stg.is_plain(segs[-1][2])


def test_stacking():
    segs, _ = stg.parse_tagged("[nervous][whisper] I think so.")
    s = segs[0][2]
    assert s["whisper"] and s["speed"] == round(1.07 * 0.95, 4) and s["gain"] == -4.5


def test_next_word_tags():
    segs, _ = stg.parse_tagged("I said [emphasis] tomorrow, not today.")
    styled = [s for s in segs if s[0] == "text" and not stg.is_plain(s[2])]
    assert [s[1] for s in styled] == ["tomorrow"] and styled[0][2]["gain"] == 3.0
    segs, _ = stg.parse_tagged("[stammer] really sure")
    assert "re- re- really" in text_of(segs)
    segs, _ = stg.parse_tagged("That was [drawn out] so good.")
    assert [s[1] for s in segs if s[0] == "text" and s[2].get("stretch")] == ["so"]


def test_unknown_and_unavailable_removed():
    segs, w = stg.parse_tagged("Hi [wobble] there.")
    assert "[" not in text_of(segs) and "wobble" not in text_of(segs) and "Unknown" in w[0]
    segs, w = stg.parse_tagged("[uh-huh] Go on.", "stock")
    assert "uh" not in text_of(segs).lower() and w
    segs, w = stg.parse_tagged("[uh-huh] Go on.", "clone", ALL)
    assert "Uh-huh" in text_of(segs) and w == []


def test_timing():
    segs, _ = stg.parse_tagged("A [pause 1.5s] b [pause 300ms] c [break] d [beat] e [short pause] f [long pause] g")
    assert [s[1] for s in segs if s[0] == "pause"] == [1.5, 0.3, stg.BREAK_SECONDS, 0.8, 0.3, 1.5]


def test_sounds_by_voice_kind():
    segs, _ = stg.parse_tagged("Well [laughs] okay.", "clone", ALL)
    assert "[laugh]" in text_of(segs) and not [s for s in segs if s[0] == "sound"]
    segs, w = stg.parse_tagged("Well [laugh] okay.", "clone", frozenset())
    assert "laugh" not in text_of(segs) and w
    segs, _ = stg.parse_tagged("Well [laugh] okay [breath] go.", "stock")
    assert [s[1] for s in segs if s[0] == "sound"] == ["laugh", "breath"] and "[" not in text_of(segs)


def test_hesitation_capitalisation():
    assert text_of(stg.parse_tagged("[um] so.")[0]).strip().startswith("Um,")
    assert "the, uh... the" in text_of(stg.parse_tagged("the, [uh] the")[0])


def test_catalog_shape():
    stock = {t["id"]: t for t in stg.catalog("af_heart")["tags"]}
    clone = {t["id"]: t for t in stg.catalog("clone:x", frozenset({"laugh"}))["tags"]}
    keys = {"id", "label", "category", "aliases", "scope", "description", "example", "available", "how"}
    assert all(set(t) == keys for t in stock.values())
    assert not stock["uh-huh"]["available"] and clone["uh-huh"]["available"]
    assert clone["laugh"]["available"] and not clone["sigh"]["available"]
    assert "cloned version" in stock["laugh"]["how"]


def test_lint_reports_tag_warnings():
    p = {"lines": [st.new_line("Hi [wobble] there.")]}
    assert any("wobble" in w for w in st.lint_project(p))


# --------------------------------------------------------------------------- slow: real Kokoro
HEARD = {
    "um": {"um", "umm", "uhm"},
    "uh": {"uh", "um", "a", "ah"},
    "er": {"erm", "um", "uh", "er"},
    "hmm": {"hmm", "hm", "um", "mm"},
    "mm-hmm": {"mhm", "mm", "hmm", "mmhmm", "mm-hmm", "uh-huh"},
}


def _render(text: str, voice: str = "af_heart"):
    line = st.new_line(text, voice)
    x, ph = st.render_line(line)
    return x, ph


def _wav(tmp_path, x, name="t"):
    from naturalvoice import audio as aio

    p = tmp_path / f"{re.sub(r'\W+', '_', name)}.wav"
    aio.save(p, x, st.SR)
    return p


def _forbidden(tag: stg.Tag) -> list[str]:
    example_words = set(re.findall(r"[a-z']+", stg.TAG.sub(" ", tag.example).lower()))
    spoken = set(re.findall(r"[a-z']+", tag.spoken.lower()))
    words = set()
    for name in (tag.id, *tag.aliases):
        words |= set(re.findall(r"[a-z']+", name.lower()))
    return sorted(words - example_words - spoken)


SWEEP = [t for t in stg._TAGS if t.category != "sound" and stg.support(t, "stock")[0]]


@pytest.mark.slow
@pytest.mark.parametrize("tag", SWEEP, ids=[t.id for t in SWEEP])
def test_tag_not_read_aloud(tag, tmp_path):
    from asr_helpers import assert_not_spoken, spoken_words

    x, ph = _render(tag.example)
    wav = _wav(tmp_path, x, tag.id)
    assert all("[" not in p["text"] for p in ph)
    assert_not_spoken(wav, _forbidden(tag))
    if tag.category == "hesitation":
        words = spoken_words(wav)
        want = HEARD.get(tag.id) or set(re.findall(r"[a-z']+", tag.spoken.lower()))
        joined = " ".join(words)
        assert (
            (want & set(words))
            or (tag.id in HEARD and any(w in joined for w in want))
            or (tag.id not in HEARD and all(w in words for w in want))
        ), f"{tag.id}: not heard in {joined!r}"


PLAIN = "The quick brown fox jumps over the lazy dog today."


@pytest.mark.slow
def test_delivery_signatures():
    from naturalvoice import tag_sounds as ts

    def sig(t):
        return ts.signature(_render(t)[0], st.SR)

    plain = sig(PLAIN)
    assert sig("[whisper] " + PLAIN)["voiced_ratio"] < plain["voiced_ratio"] * 0.5
    assert sig("[shout] " + PLAIN)["rms_db"] >= plain["rms_db"] + 2.5
    assert sig("[softly] " + PLAIN)["rms_db"] <= plain["rms_db"] - 2.5
    assert sig("[slowly] " + PLAIN)["dur"] > plain["dur"] * 1.1
    assert sig("[quickly] " + PLAIN)["dur"] < plain["dur"] * 0.92
    x = _render("And the winner is [beat] you.")[0]
    longest = run = 0
    for q in np.abs(x) < 0.003:  # longest silent gap
        run = run + 1 if q else 0
        longest = max(longest, run)
    assert 0.75 <= longest / st.SR <= 1.0
    assert sig("[excited] " + PLAIN)["f0_mean"] > sig("[sad] " + PLAIN)["f0_mean"]


@pytest.mark.slow
@pytest.mark.parametrize("tid", [t.id for t in stg.TAGS.values() if t.category == "sound"])
def test_sound_on_stock_voice(tid, tmp_path):
    """Every sound is performed on a stock voice (clone-assist or breath) and adds audio, never words."""
    from asr_helpers import assert_not_spoken

    from naturalvoice import clone

    tag = stg.TAGS[tid]
    if not tag.breath and not clone.installed():
        pytest.skip("Clone engine not installed.")
    x, _ = _render(tag.example)
    plain, _ = _render(stg.TAG.sub(" ", tag.example))
    assert len(x) > len(plain) + int((0.25 if tag.breath else 0.3) * st.SR), tid
    assert_not_spoken(_wav(tmp_path, x, tid), _forbidden(tag))
