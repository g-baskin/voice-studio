"""Speech tag library endpoints: the catalog per voice and a rendered preview of any tag."""

from __future__ import annotations

import io

from fastapi import APIRouter, Depends, HTTPException, Query, Response
from pydantic import BaseModel, Field

from . import speech_tags, studio
from .sample_library_api import local_request

router = APIRouter(prefix="/api/tags", dependencies=[Depends(local_request)])


def _voice(voice: str) -> str:
    if not studio.VOICE_ID.match(voice):
        raise HTTPException(400, "Unknown voice id.")
    return voice


def _tokens(voice: str) -> frozenset[str]:
    if speech_tags.voice_kind(voice) == "clone":
        return frozenset(studio.clone_emotion_tags())
    from . import clone

    # stock/custom sounds are performed by the cloning engine (clone-assist); without it they are unavailable
    return frozenset(speech_tags.CLONE_TOKENS) if clone.installed() else frozenset()


@router.get("")
def tags(voice: str = Query("af_heart", max_length=60)) -> dict:
    v = _voice(voice)
    return speech_tags.catalog(v, _tokens(v))


class Preview(BaseModel):
    voice: str = Field(max_length=60)
    tag: str = Field(max_length=40)
    text: str | None = Field(None, max_length=500)


@router.post("/preview")
def preview(body: Preview) -> Response:
    v = _voice(body.voice)
    tid = speech_tags.resolve(body.tag)
    if tid is None:
        raise HTTPException(404, "Unknown tag.")
    text = (body.text or "").strip() or speech_tags.TAGS[tid].example
    try:
        audio, _ = studio.render_line(studio.new_line(text, v))
    except (ValueError, RuntimeError, FileNotFoundError) as e:
        raise HTTPException(503, f"Couldn't render this preview: {e}") from e
    import soundfile as sf

    buf = io.BytesIO()
    sf.write(buf, audio, studio.SR, format="WAV", subtype="PCM_16")
    return Response(buf.getvalue(), media_type="audio/wav", headers={"Cache-Control": "no-store"})
