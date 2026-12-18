import io
import wave

from fastapi.testclient import TestClient

from app import app

client = TestClient(app)


def make_silent_wav(seconds=1, rate=16000):
    buf = io.BytesIO()
    with wave.open(buf, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(rate)
        w.writeframes(b"\x00\x00" * rate * seconds)
    return buf.getvalue()


def test_health():
    r = client.get("/health")
    assert r.status_code == 200
    body = r.json()
    assert body["status"] == "ok"
    assert body["engine"] in ("whisper", "azure")


def test_transcribe_silence():
    wav = make_silent_wav()
    r = client.post("/transcribe", files={"file": ("silence.wav", wav, "audio/wav")})
    assert r.status_code == 200
    body = r.json()
    assert "segments" in body
    assert body["segments"] == []