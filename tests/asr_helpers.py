"""Offline ASR helpers: prove inline speech tags are never read aloud. Skip when ASR is absent."""

from __future__ import annotations

import re
from pathlib import Path

import pytest

from naturalvoice import sample_library as lib


def transcript(wav: Path) -> str:
    """Lower-case transcript of `wav`; skips the calling test when the media ASR is not installed."""
    if not lib.asr_installed():
        pytest.skip("Install offline ASR with scripts/setup_media_engine.sh --asr.")
    return lib.transcribe(Path(wav))["text"].lower()


def spoken_words(wav: Path) -> list[str]:
    return re.findall(r"[a-z']+", transcript(wav))


def assert_not_spoken(wav: Path, forbidden_words: list[str] | tuple[str, ...]) -> None:
    words = spoken_words(wav)
    found = sorted({w.lower() for w in forbidden_words} & set(words))
    assert not found, f"Read aloud: {found} in transcript {' '.join(words)!r}"
