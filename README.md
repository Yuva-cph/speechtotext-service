# Speech-to-Text Service

A containerized speech-to-text API built with FastAPI and
[faster-whisper](https://github.com/SYSTRAN/faster-whisper). The API currently
transcribes audio locally with a CPU-based Whisper model. An Azure AI Speech
backend is planned; it is not implemented yet.

## Features

- `POST /transcribe` accepts an uploaded media file and an optional language.
- Returns detected language, audio and processing durations, real-time factor,
  and timestamped transcript segments.
- `GET /health` provides a basic health check.
- Docker image and GitHub Actions CI workflow.

## Run with Docker

Build the image (the build downloads and caches the default `small` model):

```sh
docker build -t speechtotext-service .
docker run --rm -p 8000:8000 speechtotext-service
```

The API will be available at `http://localhost:8000`; interactive API
documentation is at `http://localhost:8000/docs`.

To select a different model size, set `MODEL_SIZE` when running the container:

```sh
docker run --rm -p 8000:8000 -e MODEL_SIZE=base speechtotext-service
```

The default is `small`. The Docker build pre-caches `small`; using another size
may cause faster-whisper to download that model when the application starts.

## Run locally

Requires Python 3.11. Create and activate a virtual environment, then install
the dependencies:

```sh
python -m venv .venv
```

On macOS/Linux:

```sh
source .venv/bin/activate
```

On Windows PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
```

Install and start the API:

```sh
pip install -r requirements.txt
uvicorn app:app --host 0.0.0.0 --port 8000
```

Set `MODEL_SIZE` before starting `uvicorn` to choose another supported
faster-whisper model size; it defaults to `small`.

## API

### `GET /health`

Example response:

```json
{"status": "ok"}
```

### `POST /transcribe`

Send a multipart form upload with a required `file` field and an optional
`language` field. Leave `language` empty to allow language detection.

```sh
curl -X POST http://localhost:8000/transcribe \
  -F "file=@recording.wav" \
  -F "language=en"
```

The response contains the detected language, audio duration in seconds,
processing duration in seconds, real-time factor (`processing_seconds /
audio_seconds`), and a `segments` array. Each segment has `start`, `end`, and
`text` fields.

## Tests and CI

Install the development dependencies and run the test suite:

```sh
pip install -r requirements.txt -r requirements-dev.txt
pytest -q
```

GitHub Actions runs tests on pushes to `main` and pull requests, then builds the
Docker image if the tests pass. CI sets `MODEL_SIZE=tiny` to keep tests small.

## Development scripts and sample media

- `compare.py` compares `tiny`, `base`, and `small` model performance using
  `sample1.mp4`.
- `transcribe.py` is a local transcription example using `sample1.mp4`.
- `sample.mp3` and `sample1.mp4` are local sample media. `.dockerignore`
  excludes media files, the virtual environment, caches, and bytecode from
  Docker build context.
