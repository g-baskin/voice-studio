import io

import numpy as np
import pytest
import soundfile as sf
from fastapi.testclient import TestClient

from naturalvoice import server, studio


@pytest.fixture
def client():
    return TestClient(server.app, base_url="http://127.0.0.1", client=("127.0.0.1", 50000))


def test_catalog_stock_and_clone(client, monkeypatch):
    from naturalvoice import clone as clone_mod

    monkeypatch.setattr(clone_mod, "installed", lambda: True)
    r = client.get("/api/tags?voice=af_heart")
    assert r.status_code == 200
    body = r.json()
    ids = {t["id"]: t for t in body["tags"]}
    assert ids["laugh"]["available"] and ids["uh-huh"]["available"] is False
    assert {"syntax", "tags"} <= body.keys()
    monkeypatch.setattr(studio, "clone_emotion_tags", lambda: ["sigh"])
    clone = {t["id"]: t for t in client.get("/api/tags?voice=clone:0123456789ab").json()["tags"]}
    assert clone["sigh"]["available"] and not clone["laugh"]["available"]


def test_bad_voice_and_unknown_tag(client):
    assert client.get("/api/tags?voice=../x").status_code == 400
    assert client.post("/api/tags/preview", json={"voice": "nope", "tag": "laugh"}).status_code == 400
    assert client.post("/api/tags/preview", json={"voice": "af_heart", "tag": "zzz"}).status_code == 404


def test_remote_rejected():
    remote = TestClient(server.app, base_url="http://127.0.0.1", client=("192.0.2.20", 50000))
    assert remote.get("/api/tags").status_code == 403


def test_preview_uses_render_line(client, monkeypatch):
    seen = {}

    def fake(line, dictionary=None, polish=False):
        seen["text"] = line["text"]
        return np.zeros(2400, dtype=np.float32), []

    monkeypatch.setattr(studio, "render_line", fake)
    r = client.post("/api/tags/preview", json={"voice": "af_heart", "tag": "Beat"})
    assert r.status_code == 200 and r.headers["content-type"] == "audio/wav"
    assert seen["text"] == "And the winner is [beat] you."
    assert sf.info(io.BytesIO(r.content)).samplerate == studio.SR


@pytest.mark.slow
def test_preview_real_render(client):
    r = client.post("/api/tags/preview", json={"voice": "af_heart", "tag": "beat"})
    assert r.status_code == 200
    x, sr = sf.read(io.BytesIO(r.content))
    assert len(x) > sr


def test_stock_sounds_need_clone_engine(client, monkeypatch):
    from naturalvoice import clone

    monkeypatch.setattr(clone, "installed", lambda: False)
    tags = {t["id"]: t for t in client.get("/api/tags?voice=af_heart").json()["tags"]}
    assert not tags["laugh"]["available"] and "cloning engine" in tags["laugh"]["how"]
    assert tags["breath"]["available"] and tags["whisper"]["available"]
    monkeypatch.setattr(clone, "installed", lambda: True)
    assert client.get("/api/tags?voice=af_heart").json()["tags"][0]["available"]
