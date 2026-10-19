"""Tag sounds: signature sanity, whisper conversion, synthetic breaths and the clone-assisted sound cache."""

from __future__ import annotations

import re
from pathlib import Path

import numpy as np
import pytest
import soundfile as sf

from naturalvoice import clone
from naturalvoice import tag_sounds as ts

SR = 24000


def _t(sec: float = 1.0) -> np.ndarray:
    return np.arange(int(sec * SR)) / SR


def test_signature_sine_noise_bursts():
    rng = np.random.default_rng(0)
    sine = ts.signature(0.3 * np.sin(2 * np.pi * 200 * _t()), SR)
    noise = ts.signature(0.1 * rng.standard_normal(SR), SR)
    am = ts.signature(0.1 * rng.standard_normal(2 * SR) * (1 + np.sin(2 * np.pi * 5 * _t(2))), SR)
    assert sine["voiced_ratio"] > 0.9 and abs(sine["f0_mean"] - 200) < 5 and sine["f0_range"] < 5
    assert abs(sine["dur"] - 1.0) < 1e-6 and abs(sine["rms_db"] - 20 * np.log10(0.3 / np.sqrt(2))) < 0.5
    assert noise["voiced_ratio"] < 0.1 and noise["flatness"] > 0.4 > sine["flatness"]
    assert abs(am["burst_rate_hz"] - 5) < 0.6
    short = ts.signature(np.zeros(100), SR)
    assert short["dur"] > 0 and short["voiced_ratio"] == 0.0


def test_whisperize_synthetic_vowel():
    x = np.sum([0.2 / k * np.sin(2 * np.pi * 150 * k * _t()) for k in range(1, 12)], axis=0)
    w = ts.whisperize(x, SR)
    assert len(w) == len(x) and w.dtype == np.float32 and np.isfinite(w).all()
    a, b = ts.signature(x, SR), ts.signature(w, SR)
    assert b["voiced_ratio"] < 0.2 < a["voiced_ratio"] and b["flatness"] > a["flatness"]
    assert np.max(np.abs(np.diff(w))) < 0.5  # no clicks


@pytest.mark.parametrize("kind", ["breath", "inhale", "exhale"])
def test_synth_breath(kind):
    sigs = [ts.signature(ts.synth_breath(kind, SR, s), SR) for s in range(3)]
    for s in sigs:
        assert 0.3 <= s["dur"] <= 0.6
        assert -45 <= s["rms_db"] <= -35  # 15-25 dB under speech at -20 dBFS
        assert s["voiced_ratio"] < 0.1
    assert len({round(s["dur"], 3) for s in sigs}) > 1  # seeded variation
    assert np.array_equal(ts.synth_breath(kind, SR, 7), ts.synth_breath(kind, SR, 7))


def test_inhale_brighter_than_exhale():
    def centroid(x):
        p = np.abs(np.fft.rfft(x)) ** 2
        return float(np.sum(np.fft.rfftfreq(len(x), 1 / SR) * p) / np.sum(p))

    assert centroid(ts.synth_breath("inhale", SR, 0)) > centroid(ts.synth_breath("exhale", SR, 0))


def test_stock_sound_cache_key_and_missing_engine(monkeypatch, tmp_path):
    k = ts.cache_key("af_heart", "laugh", 0)
    assert k == ts.cache_key("af_heart", "laugh", 0)
    assert len({k, ts.cache_key("af_heart", "laugh", 1), ts.cache_key("am_adam", "laugh", 0)}) == 3
    assert ts.cache_key("af_heart", "sigh", 0) != k
    monkeypatch.setattr(ts, "PROMPT_PATTERN", "[{tag}] Right.")
    assert ts.cache_key("af_heart", "laugh", 0) != k
    monkeypatch.setattr(ts, "_cache_dir", lambda: tmp_path)
    monkeypatch.setattr(clone, "installed", lambda: False)
    assert ts.stock_sound("af_heart", "laugh") is None
    monkeypatch.setattr(clone, "installed", lambda: True)
    assert ts.stock_sound("af_heart", "whisper") is None  # not a clone event tag
    assert not any(tmp_path.iterdir())


def test_cut_before_word():
    sound = 0.2 * np.random.default_rng(1).standard_normal(int(0.5 * SR))
    word = 0.3 * np.sin(2 * np.pi * 180 * _t(0.4))
    x = np.concatenate([np.zeros(2400), sound, np.zeros(int(0.15 * SR)), word, np.zeros(2400)]).astype(np.float32)
    y = ts.cut_before_word(x, SR)
    assert 0.45 * SR < len(y) < 0.65 * SR
    assert len(ts.cut_before_word(np.concatenate([sound, word]).astype(np.float32), SR)) == 0  # no gap: fail


@pytest.mark.slow
def test_whisperize_kokoro_intelligible(tmp_path: Path):
    from asr_helpers import spoken_words

    from naturalvoice import tts

    text = "The quick brown fox jumps over the lazy dog near the river bank."
    x, sr = tts.speak_kokoro(text, "af_heart")
    w = ts.whisperize(x, sr)
    assert len(w) == len(x)
    a, b = ts.signature(x, sr), ts.signature(w, sr)
    assert b["voiced_ratio"] < 0.5 * a["voiced_ratio"] and b["flatness"] > a["flatness"]
    sf.write(tmp_path / "w.wav", w, sr)
    heard = set(spoken_words(tmp_path / "w.wav"))
    want = set(re.findall(r"[a-z]+", text.lower()))
    assert len(heard & want) >= 0.7 * len(want), heard


@pytest.mark.slow
def test_stock_sound_laugh_end_to_end(tmp_path: Path):
    from asr_helpers import assert_not_spoken

    if not clone.installed():
        pytest.skip("Clone engine not installed.")
    y = ts.stock_sound("af_heart", "laugh")
    assert y is not None and y.dtype == np.float32
    assert 0.3 <= len(y) / clone.SR <= 2.0
    sf.write(tmp_path / "laugh.wav", y, clone.SR)
    assert_not_spoken(tmp_path / "laugh.wav", ["laugh", "laughs", "laughing", "okay"])
    again = ts.stock_sound("af_heart", "laugh")
    assert again is not None and np.array_equal(again, y)  # served from the cache
