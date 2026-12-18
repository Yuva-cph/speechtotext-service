import httpx

from transcribers import AzureSpeechTranscriber


def test_azure_parses_response(tmp_path):
    audio = tmp_path / "a.wav"
    audio.write_bytes(b"fake audio")

    def handler(request: httpx.Request) -> httpx.Response:
        assert request.headers["Ocp-Apim-Subscription-Key"] == "test-key"
        assert "transcriptions:transcribe" in str(request.url)
        return httpx.Response(200, json={
            "durationMilliseconds": 3000,
            "combinedPhrases": [{"text": "hello world"}],
            "phrases": [{
                "offsetMilliseconds": 0,
                "durationMilliseconds": 1500,
                "text": "hello world",
                "locale": "en-US",
            }],
        })

    client = httpx.Client(transport=httpx.MockTransport(handler))
    transcriber = AzureSpeechTranscriber("test-key", "westeurope", client=client)
    result = transcriber.transcribe(str(audio), language="en-US")

    assert result.duration == 3.0
    assert result.language == "en-US"
    assert result.segments[0].text == "hello world"
    assert result.segments[0].end == 1.5