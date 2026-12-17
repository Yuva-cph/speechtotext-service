from faster_whisper import WhisperModel

model = WhisperModel("base", device="cpu", compute_type="int8")
segments, info = model.transcribe("C:/Users/raniy/temp1/sample1.mp4")

print("Language:", info.language)
for s in segments:
    print(f"[{s.start:.1f}s -> {s.end:.1f}s] {s.text}")
