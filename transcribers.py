import json
import os
from dataclasses import dataclass

import httpx


@dataclass
class Segment:
    start: float
    end: float
    text: str


@dataclass
class TranscriptionResult:
    language: str
    duration: float
    segments: list[Segment]


class WhisperTranscriber:
    def __init__(self, model_size: str = "small"):
        from faster_whisper import WhisperModel  # imported here so Azure mode doesn't need it

        self.model = WhisperModel(model_size, device="cpu", compute_type="int8")

    def transcribe(self, path: str, language: str | None = None) -> TranscriptionResult:
        segments, info = self.model.transcribe(path, language=language or None, vad_filter=True)
        return TranscriptionResult(
            language=info.language,
            duration=info.duration,
            segments=[Segment(s.start, s.end, s.text.strip()) for s in segments],
        )


class AzureSpeechTranscriber:
    API_VERSION = "2024-11-15"

    def __init__(self, key: str, region: str, client: httpx.Client | None = None):
        self.url = f"https://{region}.api.cognitive.microsoft.com/speechtotext/transcriptions:transcribe"
        self.key = key
        self.client = client or httpx.Client(timeout=300)

    def transcribe(self, path: str, language: str | None = None) -> TranscriptionResult:
        # Azure expects a locale such as "en-US", not "en"
        definition = {"locales": [language]} if language else {}
        with open(path, "rb") as f:
            resp = self.client.post(
                self.url,
                params={"api-version": self.API_VERSION},
                headers={"Ocp-Apim-Subscription-Key": self.key},
                files={"audio": (os.path.basename(path), f)},
                data={"definition": json.dumps(definition)},
            )
        resp.raise_for_status()
        body = resp.json()

        phrases = body.get("phrases", [])
        segments = [
            Segment(
                start=p["offsetMilliseconds"] / 1000,
                end=(p["offsetMilliseconds"] + p["durationMilliseconds"]) / 1000,
                text=p["text"],
            )
            for p in phrases
        ]
        detected = phrases[0].get("locale") if phrases else None
        return TranscriptionResult(
            language=detected or language or "unknown",
            duration=body.get("durationMilliseconds", 0) / 1000,
            segments=segments,
        )


def get_transcriber():
    engine = os.getenv("STT_ENGINE", "whisper")
    if engine == "azure":
        return engine, AzureSpeechTranscriber(
            os.environ["AZURE_SPEECH_KEY"], os.environ["AZURE_SPEECH_REGION"]
        )
    return "whisper", WhisperTranscriber(os.getenv("MODEL_SIZE", "small"))