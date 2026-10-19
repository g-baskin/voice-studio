"""Offline ASR integration check with generated stock speech."""

import pytest
import soundfile as sf

from asr_helpers import assert_not_spoken, spoken_words
from naturalvoice import tts


def render(tmp_path, text):
    if not (tts.MODEL_DIR / "kokoro-v1.0.onnx").exists():
        pytest.skip("Install stock models for the ASR check.")
    speech, rate = tts.speak_kokoro(text, "af_heart")
    path = tmp_path / "speech.wav"
    sf.write(path, speech, rate)
    return path


@pytest.mark.slow
def test_transcript_of_plain_sentence(tmp_path):
    words = spoken_words(render(tmp_path, "Hello there, this is a test."))
    assert "hello" in words and "test" in words


@pytest.mark.slow
def test_detects_word_read_aloud(tmp_path):
    wav = render(tmp_path, "I laugh at the bracket")
    with pytest.raises(AssertionError, match="laugh"):
        assert_not_spoken(wav, ["laugh"])
