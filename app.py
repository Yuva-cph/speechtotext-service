# import os
# import tempfile
# import time

# from fastapi import FastAPI, File, Form, UploadFile
# from faster_whisper import WhisperModel

# app = FastAPI(title="Transcription Service")

# # Loaded ONCE when the server starts, not on every request
# # model = WhisperModel("small", device="cpu", compute_type="int8")
# model = WhisperModel(os.getenv("MODEL_SIZE", "small"), device="cpu", compute_type="int8")


# @app.get("/health")
# def health():
#     return {"status": "ok"}


# @app.post("/transcribe")
# def transcribe(file: UploadFile = File(...), language: str = Form("")):
#     suffix = os.path.splitext(file.filename)[1]
#     with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as tmp:
#         tmp.write(file.file.read())
#         path = tmp.name

#     try:
#         start = time.time()
#         segments, info = model.transcribe(
#             path, language=language or None, vad_filter=True
#         )
#         results = [
#             {"start": round(s.start, 2), "end": round(s.end, 2), "text": s.text.strip()}
#             for s in segments
#         ]
#         elapsed = time.time() - start
#     finally:
#         os.remove(path)

#     return {
#         "language": info.language,
#         "audio_seconds": round(info.duration, 1),
#         "processing_seconds": round(elapsed, 1),
#         "rtf": round(elapsed / info.duration, 2),
#         "segments": results,
#         }



import os
import tempfile
import time

from fastapi import FastAPI, File, Form, UploadFile

from transcribers import get_transcriber

app = FastAPI(title="Transcription Service")

ENGINE, transcriber = get_transcriber()  # loaded once at startup


@app.get("/health")
def health():
    return {"status": "ok", "engine": ENGINE}


@app.post("/transcribe")
def transcribe(file: UploadFile = File(...), language: str = Form("")):
    suffix = os.path.splitext(file.filename)[1]
    with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as tmp:
        tmp.write(file.file.read())
        path = tmp.name

    try:
        start = time.time()
        result = transcriber.transcribe(path, language=language or None)
        elapsed = time.time() - start
    finally:
        os.remove(path)

    return {
        "engine": ENGINE,
        "language": result.language,
        "audio_seconds": round(result.duration, 1),
        "processing_seconds": round(elapsed, 1),
        "rtf": round(elapsed / result.duration, 2) if result.duration else None,
        "segments": [
            {"start": round(s.start, 2), "end": round(s.end, 2), "text": s.text}
            for s in result.segments
        ],
    }