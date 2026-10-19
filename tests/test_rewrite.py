import re

import pytest
from fastapi.testclient import TestClient

from naturalvoice import rewrite as rw, server


@pytest.mark.parametrize(
    "n,words",
    [
        (0, "zero"),
        (13, "thirteen"),
        (21, "twenty-one"),
        (100, "one hundred"),
        (1234, "one thousand two hundred thirty-four"),
        (2500000, "two million five hundred thousand"),
    ],
)
def test_int_words(n, words):
    assert rw.int_to_words(n) == words


def test_ordinals_and_years():
    assert (
        rw.ordinal_words(1) == "first"
        and rw.ordinal_words(22) == "twenty-second"
        and rw.ordinal_words(40) == "fortieth"
    )
    assert rw.year_words(1990) == "nineteen ninety" and rw.year_words(1905) == "nineteen oh five"
    assert rw.year_words(2024) == "twenty twenty-four" and rw.year_words(2005) == "two thousand five"


def test_rule_rewrite_spells_things_out():
    out = rw.rule_rewrite("Dr. Lee paid $5.50 on the 3rd, 25% off, for 1,200 items at 9:30 am & more.")["text"]
    for want in (
        "Doctor Lee",
        "five dollars and fifty cents",
        "third",
        "twenty-five percent",
        "one thousand two hundred items",
        "nine thirty a m",
        "and more",
    ):
        assert want in out.lower() or want.lower() in out.lower(), (want, out)
    assert not any(c.isdigit() for c in out) and "$" not in out and "%" not in out


def test_links_markdown_and_splitting():
    r = rw.rule_rewrite("**Visit** https://example.com now or mail me@site.org. " + "word " * 30 + "and then stop.")
    assert "the link" in r["text"] and "me at site dot org" in r["text"] and "*" not in r["text"]
    assert max(len(s.split()) for s in r["text"].split(".") if s.strip()) <= 32
    assert any("Split" in n for n in r["notes"])


def test_tags_survive_and_noop():
    assert "[laugh]" in rw.rule_rewrite("That was funny [laugh] really.")["text"]
    assert rw.rule_rewrite("Hello there.")["notes"] == ["Nothing needed fixing."]
    assert "don't" in rw.rule_rewrite("We do not mind.", conversational=True)["text"]


def test_api(monkeypatch):
    c = TestClient(server.app)
    assert c.get("/api/rewrite/status").json()["rules"] is True
    r = c.post("/api/rewrite", json={"text": "It costs $3."}).json()
    assert r["text"] == "It costs three dollars." and r["engine"] == "built-in rules"
    assert c.post("/api/rewrite", json={"text": ""}).status_code == 422
    assert c.post("/api/rewrite", json={"text": "x", "mode": "nope"}).status_code == 400
    monkeypatch.delenv("OPENAI_API_KEY", raising=False)
    monkeypatch.delenv("NATURALVOICE_LLM_URL", raising=False)
    monkeypatch.setattr(rw, "llm_available", lambda: {"available": False, "via": None})
    r = c.post("/api/rewrite", json={"text": "hi", "mode": "llm"})
    assert r.status_code == 503 and "OPENROUTER_API_KEY" in r.json()["detail"]
    assert c.post("/api/rewrite", json={"text": "hi", "mode": "llm", "tone": "bad"}).status_code in (400, 503)


def test_bracket_tags_are_protected():
    out = rw.rule_rewrite("Save 50% & more [pause 1s] e.g. today [clear throat] 3 items.")["text"]
    assert "[pause 1s]" in out and "[clear throat]" in out
    assert "fifty percent and more" in out and "three items" in out and "ones" not in out


def test_many_tags_all_restored():
    src = " ".join(f"{i} [laugh]" for i in range(15))
    out = rw.rule_rewrite(src)["text"]
    assert out.count("[laugh]") == 15 and not any(c.isdigit() for c in out)


def test_no_is_only_number_before_digits():
    assert rw.rule_rewrite("No. What is it?")["text"].startswith("No. What")
    assert "number five" in rw.rule_rewrite("See No. 5 now.")["text"]


PARA = (
    "Our new studio opens on Monday, and we would love to see you there. The space was designed by Maria Lopez, "
    "who spent two years working with local builders to make every room quiet, bright and easy to use. "
    "You can book a session online, bring your own gear or borrow ours, and stay for as long as the project needs, "
    "whether that is an hour for a quick voice-over or a whole weekend for an album. "
    "Prices start at forty dollars an hour. Members get priority booking, free coffee and a discount on every "
    "session. If you are not sure where to begin, just call us. We will walk you through it, answer your "
    "questions and help you plan."
)
FILLERS = ("[um]", "[uh]")


def _count(text, items):
    return sum(text.count(i) for i in items)


@pytest.mark.parametrize("seed", range(12))
def test_naturalize_density_and_placement(seed):
    words = len(PARA.split())
    sub = rw.naturalize(PARA, "subtle", seed)
    conv = rw.naturalize(PARA, "conversational", seed)
    assert _count(sub["text"], FILLERS) <= words // 100
    conv_fillers = [c for c in conv["changes"] if c["tag"] != "[breath]"]
    assert len(conv_fillers) <= words * 3 // 100
    assert not any(c["tag"] in ("well", "so", "you know") for c in sub["changes"])
    for r in (sub, conv):
        idx = sorted(c["index"] for c in r["changes"])
        assert all(b - a >= 2 for a, b in zip(idx, idx[1:]))  # never two events in a row
        assert all(i >= 2 for i in idx)
        assert r["text"].split()[:2] == PARA.split()[:2]
        assert "Maria Lopez" in r["text"] and "forty dollars" in r["text"]
        assert not re.search(r"\]\s*\[", r["text"])
        for c in r["changes"]:  # only after a sentence/clause boundary
            prev = PARA.split()[c["index"] - 1]
            assert prev[-1] in ".,;:!?", c
        if any(c["tag"] == "[breath]" for c in r["changes"]):
            assert r["text"].count("[breath]") <= max(1, words // 100)


def test_naturalize_um_long_uh_short_and_determinism():
    a = rw.naturalize(PARA, "conversational", 3)
    assert a == rw.naturalize(PARA, "conversational", 3)
    assert {rw.naturalize(PARA, "conversational", s)["text"] for s in range(8)} != {a["text"]}
    for s in range(20):
        r = rw.naturalize(PARA, "conversational", s)
        for c in r["changes"]:
            if c["tag"] in FILLERS:
                assert ("longer" in c["reason"]) == (c["tag"] == "[um]")


def test_naturalize_respects_tags_numbers_names_quotes():
    src = (
        'We spoke to Paris, France and London, England today. She said "wait, stop, listen, now, please" '
        "then left [laugh]. The total was 1, 200 and then 3, 400, really. [sigh] Then, finally, we went home, "
        "tired, happy, done. " * 6
    )
    for s in range(15):
        out = rw.naturalize(src, "conversational", s)["text"]
        assert "Paris, France" in out and "London, England" in out and "1, 200" in out and "3, 400" in out
        assert out.count("[laugh]") == 6 and out.count("[sigh]") == 6
        for q in re.findall(r'"[^"]*"', out):
            assert "[" not in q and "you know" not in q
        assert not re.search(r"\[(um|uh|breath)\]\s*\[(laugh|sigh)\]|\[(laugh|sigh)\]\s*\[(um|uh|breath)\]", out)


def test_naturalize_paragraph_breath_and_short_text():
    assert rw.naturalize("Hello there.", "conversational")["changes"] == []
    two = PARA + "\n\nSecond paragraph starts here, and it keeps going for a while."
    found = any("\n\n[breath] Second" in rw.naturalize(two, "subtle", s)["text"] for s in range(20))
    assert found


def test_rule_rewrite_natural_option():
    base = rw.rule_rewrite(PARA)
    assert base == rw.rule_rewrite(PARA, natural="off") and "changes" not in base
    r = rw.rule_rewrite(PARA, natural="conversational", seed=1)
    assert r["changes"] and any("natural speech" in n for n in r["notes"])
    with pytest.raises(ValueError):
        rw.rule_rewrite(PARA, natural="loud")


def test_api_natural_and_llm_allow_list(monkeypatch):
    c = TestClient(server.app)
    assert c.get("/api/rewrite/status").json()["natural"] == ["off", "subtle", "conversational"]
    off = c.post("/api/rewrite", json={"text": PARA}).json()
    assert "[um]" not in off["text"] and "[uh]" not in off["text"]
    r = c.post("/api/rewrite", json={"text": PARA, "natural": "conversational", "seed": 2}).json()
    assert r["changes"]
    assert c.post("/api/rewrite", json={"text": PARA, "natural": "wild"}).status_code == 422
    seen = {}

    def fake(system, user, temperature=0.4, timeout=90):
        seen["system"] = system
        return "So [um] here we go [whisper] now [pause 1s] done [laugh]."

    monkeypatch.setattr(rw, "chat", fake)
    out = rw.llm_rewrite("here we go [laugh]", natural="subtle")
    assert "[um]" in seen["system"] and "sparingly" in seen["system"]
    assert out["text"] == "So [um] here we go now [pause 1s] done [laugh]."
    assert any("[whisper]" in n for n in out["notes"])
    rw.llm_rewrite("x")
    assert "[um]" not in seen["system"]
