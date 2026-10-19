"""Speech-tag sounds: whisper conversion, synthetic breaths, clone-assisted sounds and acoustic signatures.

- ``whisperize`` turns voiced speech into a whisper of the same words (frame-wise LPC, noise excitation).
- ``synth_breath`` makes a breath, inhale or exhale from shaped noise, sized to sit ~20 dB under speech.
- ``stock_sound`` performs a Chatterbox event tag (laugh, sigh, ...) in a stock or custom Kokoro voice by
  cloning a private Kokoro reference of that voice. References and sounds live only in a private cache,
  never in the user's cloned-voice library (custom and cloned voices stay distinct).
- ``signature`` measures simple acoustic properties used by tests to check that tags are performed.
"""

from __future__ import annotations

import hashlib
import json
import tempfile
import uuid
from pathlib import Path
from typing import Literal

import numpy as np
from scipy import linalg, signal

SR = 24000
SOUND_VERSION = 1  # bump when the reference text, prompt, cut or level logic changes

# --------------------------------------------------------------------------- clone-assist tuning
# A spike is still measuring which prompt and cut work best; tune these after its report.
PROMPT_PATTERN = "[{tag}] Okay."  # the tag is performed, then a short word we cut off
CUT_FRAME_S = 0.01  # analysis hop for the cut
CUT_SILENCE_DB = -35.0  # frames this far below the loudest frame count as a gap
CUT_MIN_GAP_S = 0.06  # shortest gap accepted between the sound and the word
CUT_WORD_MIN_S = 0.2  # the word after the last gap must be at least this long
CUT_TAIL_FADE_MS = 30.0  # fade at the cut so the sound ends without a click
CUT_MIN_SOUND_S = 0.15  # shorter results are treated as a failed render
REF_TEXT = (
    "Hello there. This is a short recording of my normal speaking voice. "
    "I read it at an easy, steady pace, the way I would explain something to a friend. "
    "Nothing dramatic, just clear and relaxed."
)
# Sound level relative to the reference speech (active RMS), in dB.
LEVEL_OFFSET_DB: dict[str, float] = {
    "laugh": -2.0,
    "chuckle": -5.0,
    "sigh": -8.0,
    "gasp": -6.0,
    "cough": -3.0,
    "clear throat": -5.0,
    "sniff": -10.0,
    "groan": -5.0,
    "shush": -8.0,
}
DEFAULT_LEVEL_OFFSET_DB = -5.0

# --------------------------------------------------------------------------- helpers


def _frames(x: np.ndarray, n: int, hop: int) -> np.ndarray:
    if len(x) < n:
        x = np.pad(x, (0, n - len(x)))
    count = 1 + (len(x) - n) // hop
    idx = np.arange(n)[None, :] + hop * np.arange(count)[:, None]
    return x[idx]


def _db(v: float) -> float:
    return float(20 * np.log10(max(v, 1e-10)))


def _active_rms(x: np.ndarray, sr: int, floor_db: float = -35.0) -> float:
    """RMS over frames within `floor_db` of the loudest 20 ms frame (ignores silences)."""
    x = np.asarray(x, dtype=np.float64)
    if not x.size:
        return 0.0
    hop = max(1, int(0.02 * sr))
    fr = _frames(x, hop, hop)
    e = np.mean(fr**2, axis=1)
    if e.max() <= 0:
        return 0.0
    keep = e > e.max() * 10 ** (floor_db / 10)
    return float(np.sqrt(np.mean(e[keep])))


# --------------------------------------------------------------------------- whisper


def _lpc(frame: np.ndarray, order: int) -> tuple[np.ndarray, float]:
    """LPC polynomial [1, a1..ap] and prediction-error power by the autocorrelation method."""
    r = np.correlate(frame, frame, "full")[len(frame) - 1 : len(frame) + order]
    if r[0] <= 1e-12:
        return np.r_[1.0, np.zeros(order)], 0.0
    lag = np.exp(-0.5 * (2 * np.pi * 60 / 24000 * np.arange(order + 1)) ** 2)  # mild lag window
    r = r * lag
    r[0] *= 1.0001  # white-noise correction keeps the filter stable
    a = linalg.solve_toeplitz(r[:order], -r[1 : order + 1])
    err = float(r[0] + np.dot(a, r[1 : order + 1]))
    return np.r_[1.0, a], max(err, 0.0)


def whisperize(x: np.ndarray, sr: int, seed: int = 0) -> np.ndarray:
    """Same-length whisper of voiced speech: LPC envelope per frame re-excited with noise, overlap-added."""
    x = np.asarray(x, dtype=np.float64).ravel()
    n_in = len(x)
    if n_in == 0:
        return np.zeros(0, dtype=np.float32)
    rng = np.random.default_rng(seed)
    n = int(0.03 * sr) // 2 * 2
    hop = n // 2
    order = int(sr / 1000) + 4
    win = np.hanning(n + 2)[1:-1]  # periodic-ish Hann: 50 % overlap sums to ~1
    pad = np.pad(x, (n, n + hop))
    pre = signal.lfilter([1, -0.97], [1], pad)  # analysis on pre-emphasised speech
    out = np.zeros(len(pad))
    norm = np.zeros(len(pad))
    for start in range(0, len(pad) - n + 1, hop):
        seg = pad[start : start + n]
        rms = np.sqrt(np.mean((seg * win) ** 2))
        norm[start : start + n] += win
        if rms < 1e-7:
            continue
        a, _ = _lpc(pre[start : start + n] * win, order)
        noise = rng.standard_normal(n + order * 4)
        y = signal.lfilter([1.0], a, noise)[order * 4 :]
        y = signal.lfilter([1.0], [1, -0.6], y)  # partial de-emphasis: keeps a slight high-frequency lift
        y *= win
        y *= rms / (np.sqrt(np.mean(y**2)) + 1e-12)
        out[start : start + n] += y
    out = out / np.maximum(norm, 1e-3) * (norm > 1e-3)
    out = out[n : n + n_in] * 10 ** (-3 / 20)  # whispers are a little quieter
    peak = np.max(np.abs(out))
    if peak > 0.98:
        out *= 0.98 / peak
    return out.astype(np.float32)


# --------------------------------------------------------------------------- breaths

BreathKind = Literal["breath", "inhale", "exhale"]
_BREATH = {
    # duration range s, level dBFS (active RMS), envelope (attack, decay) exponents, brightness start->end
    "breath": ((0.30, 0.50), -40.0, (1.4, 1.8), (0.5, 0.5)),
    "inhale": ((0.35, 0.55), -39.0, (1.8, 1.0), (0.3, 0.8)),
    "exhale": ((0.40, 0.60), -42.0, (0.8, 2.2), (0.5, 0.15)),
}


def _shape(noise: np.ndarray, sr: int, formants: list[tuple[float, float, float]], tilt: float) -> np.ndarray:
    """Colour noise in the frequency domain: gaussian formant bumps (hz, width, dB) over a spectral tilt."""
    spec = np.fft.rfft(noise)
    f = np.fft.rfftfreq(len(noise), 1 / sr)
    mag_db = tilt * np.log2(np.maximum(f, 100) / 1000)
    mag_db += sum(db * np.exp(-0.5 * ((f - hz) / bw) ** 2) for hz, bw, db in formants)
    mag = 10 ** (mag_db / 20) * (f > 150) * (f < 9000)
    return np.fft.irfft(spec * mag, len(noise))


def synth_breath(kind: BreathKind, sr: int, seed: int) -> np.ndarray:
    """A natural-sounding breath (0.3-0.6 s) of shaped noise; ~20 dB below speech at -20 dBFS RMS."""
    if kind not in _BREATH:
        raise ValueError(f"Unknown breath kind: {kind}")
    (lo, hi), level, (att, dec), (b0, b1) = _BREATH[kind]
    rng = np.random.default_rng([seed, list(_BREATH).index(kind)])
    n = int(rng.uniform(lo, hi) * sr)
    j = lambda v, s=0.08: v * (1 + rng.uniform(-s, s))  # noqa: E731
    formants = [(j(650), j(250), j(9)), (j(1250), j(350), j(7)), (j(2600), j(600), j(5)), (j(4200), 900, j(3))]
    dark = _shape(rng.standard_normal(n), sr, formants, -6.0)
    bright = _shape(rng.standard_normal(n), sr, formants + [(j(5500), 1500, 6.0)], -1.5)
    dark /= np.std(dark) + 1e-12
    bright /= np.std(bright) + 1e-12
    t = np.linspace(0, 1, n)
    mix = b0 + (b1 - b0) * t  # inhale gets brighter (rising), exhale darker (falling)
    y = np.sqrt(1 - mix) * dark + np.sqrt(mix) * bright
    peak_at = {"inhale": 0.6, "exhale": 0.25, "breath": 0.4}[kind] * j(1.0, 0.1)
    env = np.where(t < peak_at, (t / peak_at) ** att, ((1 - t) / (1 - peak_at)) ** dec)
    flutter = 1 + 0.12 * signal.lfilter([0.02], [1, -0.98], rng.standard_normal(n)) * 10
    y = y * env * np.clip(flutter, 0.6, 1.4)
    y = y - np.mean(y)
    fade = min(int(0.01 * sr), n // 2)
    ramp = 0.5 - 0.5 * np.cos(np.linspace(0, np.pi, fade))
    y[:fade] *= ramp
    y[-fade:] *= ramp[::-1]
    y *= 10 ** ((level + rng.uniform(-1.5, 1.5)) / 20) / (_active_rms(y, sr) + 1e-12)
    return y.astype(np.float32)


# --------------------------------------------------------------------------- signature


def _voicing(fr: np.ndarray, sr: int) -> tuple[np.ndarray, np.ndarray]:
    """Per frame: normalised autocorrelation peak in the 60-400 Hz lag range, and its F0."""
    n = fr.shape[1]
    lo, hi = int(sr / 400), min(int(sr / 60), n - 2)
    fr = fr - fr.mean(axis=1, keepdims=True)
    spec = np.fft.rfft(fr, 2 * n, axis=1)
    ac = np.fft.irfft(np.abs(spec) ** 2, axis=1)[:, :n]
    e = np.cumsum(fr**2, axis=1)
    tot = e[:, -1:]
    lags = np.arange(lo, hi + 1)
    head = e[:, n - 1 - lags]  # energy of x[0:n-k]
    tail = tot - np.c_[np.zeros(len(fr)), e][:, lags]  # energy of x[k:n]
    nac = ac[:, lags] / np.sqrt(head * tail + 1e-12)
    # first lag reaching 90 % of the best peak avoids octave errors (multiples of the period)
    first = np.argmax(nac >= 0.9 * nac.max(axis=1, keepdims=True), axis=1)
    best = first.copy()
    for i in range(len(best)):  # climb to the local maximum
        while best[i] + 1 < nac.shape[1] and nac[i, best[i] + 1] > nac[i, best[i]]:
            best[i] += 1
    return nac[np.arange(len(fr)), best], sr / lags[best]


def signature(x: np.ndarray, sr: int) -> dict:
    """dur, rms_db (active), voiced_ratio, flatness, f0_mean, f0_range (Hz, p95-p5), burst_rate_hz."""
    x = np.asarray(x, dtype=np.float64).ravel()
    out = {"dur": len(x) / sr, "rms_db": -120.0, "voiced_ratio": 0.0, "flatness": 0.0, "f0_mean": 0.0,
           "f0_range": 0.0, "burst_rate_hz": 0.0}  # fmt: skip
    n, hop = int(0.04 * sr), int(0.01 * sr)
    if len(x) < hop * 2 or not np.any(x):
        return out
    fr = _frames(x, n, hop)
    e = np.mean(fr**2, axis=1)
    active = (e > e.max() * 10 ** (-35 / 10)) & (e > 1e-12)
    out["rms_db"] = _db(float(np.sqrt(np.mean(e[active]))))
    a = fr[active] * np.hanning(n)
    pw = np.abs(np.fft.rfft(a, axis=1)) ** 2 + 1e-12
    out["flatness"] = float(np.mean(np.exp(np.mean(np.log(pw), axis=1)) / np.mean(pw, axis=1)))
    peak, f0 = _voicing(fr[active], sr)
    voiced = peak > 0.5
    out["voiced_ratio"] = float(np.mean(voiced))
    if voiced.sum() >= 2:
        out["f0_mean"] = float(np.mean(f0[voiced]))
        p5, p95 = np.percentile(f0[voiced], [5, 95])
        out["f0_range"] = float(p95 - p5)
    env = np.sqrt(e)
    if len(env) >= 20:
        env = env - env.mean()
        nfft = max(1024, 1 << int(np.ceil(np.log2(len(env)))))
        spec = np.abs(np.fft.rfft(env * np.hanning(len(env)), nfft))
        f = np.fft.rfftfreq(nfft, hop / sr)
        band = (f >= 2) & (f <= 10)
        if spec[band].max() > 1e-9:
            out["burst_rate_hz"] = float(f[band][np.argmax(spec[band])])
    return out


# --------------------------------------------------------------------------- clone-assisted sounds


def _cache_dir() -> Path:
    from . import voices

    return Path(voices.DATA_DIR) / "cache" / "tag_sounds"


def _engine_version() -> str:
    import tomllib

    from . import clone

    try:
        return str(tomllib.loads((clone.ENGINE_DIR / "pyproject.toml").read_text())["project"]["version"])
    except (OSError, KeyError, ValueError):
        return "unknown"


def cache_key(voice_id: str, tag_id: str, variant: int = 0) -> str:
    """Stable key for one performed sound: voice, tag, variant, engine version and the tuning in force."""
    tuning = [PROMPT_PATTERN, CUT_SILENCE_DB, CUT_MIN_GAP_S, CUT_WORD_MIN_S, REF_TEXT, SOUND_VERSION]
    blob = json.dumps([voice_id, tag_id, int(variant), _engine_version(), tuning])
    return hashlib.sha256(blob.encode()).hexdigest()[:24]


def _reference(voice_id: str) -> Path:
    """Private Kokoro reference of a stock/custom voice for the clone engine (cached, not a cloned voice)."""
    from . import clone, tts

    key = hashlib.sha256(json.dumps([voice_id, REF_TEXT, SOUND_VERSION]).encode()).hexdigest()[:24]
    dst = _cache_dir() / "refs" / f"{key}.wav"
    if dst.exists():
        return dst
    import soundfile as sf

    dst.parent.mkdir(parents=True, exist_ok=True)
    x, sr = tts.speak_kokoro(REF_TEXT, voice_id)
    with tempfile.TemporaryDirectory(prefix="nv-tagref-") as td:
        raw = Path(td) / "raw.wav"
        sf.write(str(raw), x, sr)
        tmp = dst.with_suffix(f".{uuid.uuid4().hex}.wav")
        clone.prepare_reference(raw, tmp)
        tmp.replace(dst)
    return dst


def cut_before_word(x: np.ndarray, sr: int) -> np.ndarray:
    """Keep the sound before the final word: cut at the last silent gap leaving >= CUT_WORD_MIN_S of word."""
    hop = max(1, int(CUT_FRAME_S * sr))
    if len(x) < hop * 4:
        return x[:0]
    e = np.mean(_frames(np.asarray(x, dtype=np.float64), hop, hop) ** 2, axis=1)
    quiet = 10 * np.log10(e / (e.max() + 1e-20) + 1e-20) < CUT_SILENCE_DB
    loud = np.flatnonzero(~quiet)
    if not loud.size:
        return x[:0]
    first, last = loud[0], loud[-1]
    min_gap, min_word = int(CUT_MIN_GAP_S / CUT_FRAME_S), int(CUT_WORD_MIN_S / CUT_FRAME_S)
    run, cut = 0, None
    for i in range(last - min_word, first, -1):  # walk back from the word's end
        run = run + 1 if quiet[i] else 0
        if run >= min_gap:
            cut = i + run // 2
            break
    if cut is None:
        return x[:0]
    y = np.asarray(x[max(0, first * hop - int(0.02 * sr)) : cut * hop], dtype=np.float32).copy()
    f = min(int(CUT_TAIL_FADE_MS / 1000 * sr), len(y) // 2)
    if f > 0:
        y[-f:] *= np.linspace(1, 0, f, dtype=np.float32)
        g = min(int(0.005 * sr), len(y) // 2)
        y[:g] *= np.linspace(0, 1, g, dtype=np.float32)
    return y


def stock_sound(voice_id: str, tag_id: str, seed: int = 0) -> np.ndarray | None:
    """24 kHz mono float32 `tag_id` sound performed in a cloned copy of a stock/custom voice; cached.

    Returns None when the clone engine is missing, the tag is not a clone event tag or the cut fails."""
    from . import clone

    tag_id = tag_id.strip().lower()
    if f"[{tag_id}]" not in clone.EMOTION_TAGS or not clone.installed():
        return None
    path = _cache_dir() / "sounds" / f"{cache_key(voice_id, tag_id, seed)}.npy"
    if path.exists():
        return np.load(path).astype(np.float32)
    ref = _reference(voice_id)
    with tempfile.TemporaryDirectory(prefix="nv-tagsound-") as td:
        out = Path(td) / "out.npy"
        text = PROMPT_PATTERN.format(tag=tag_id)
        clone._worker.call({"op": "speak", "text": text, "ref": str(ref), "out": str(out), "seed": seed}, timeout=300)
        raw = np.load(out).astype(np.float32)
    y = cut_before_word(raw, clone.SR)
    if len(y) < CUT_MIN_SOUND_S * clone.SR:
        return None
    import soundfile as sf

    ref_rms = _active_rms(sf.read(str(ref), dtype="float32")[0], clone.SR)
    target = ref_rms * 10 ** (LEVEL_OFFSET_DB.get(tag_id, DEFAULT_LEVEL_OFFSET_DB) / 20)
    y = y * (target / (_active_rms(y, clone.SR) + 1e-12))
    peak = float(np.max(np.abs(y)))
    if peak > 0.98:
        y *= 0.98 / peak
    y = y.astype(np.float32)
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(f".{uuid.uuid4().hex}.npy")
    np.save(tmp, y)
    tmp.replace(path)
    return y
