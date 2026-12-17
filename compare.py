# import time
#from faster_whisper import WhisperModel

#AUDIO = "sample1.mp4"   # use your file name

#for size in ["tiny", "base", "small"]:
 #   model = WhisperModel(size, device="cpu", compute_type="int8")
 #   start = time.time()
 #   segments, info = model.transcribe(AUDIO)
 #   text = " ".join(s.text.strip() for s in segments)
 #   elapsed = time.time() - start

 #   print(f"\n=== {size} ===")
 #   print(f"Audio: {info.duration:.1f}s | Time: {elapsed:.1f}s | RTF: {elapsed / info.duration:.2f}")
 #   print(text[:300])

#


import time
from faster_whisper import WhisperModel

AUDIO = "sample1.mp4"   # your file name

# Warm-up so the first model isn't penalized
WhisperModel("tiny", device="cpu", compute_type="int8").transcribe(AUDIO)[0]

for size in ["tiny", "base", "small"]:
    model = WhisperModel(size, device="cpu", compute_type="int8")
    start = time.time()
    segments, info = model.transcribe(AUDIO)
    text = " ".join(s.text.strip() for s in segments)
    elapsed = time.time() - start

    print(f"\n=== {size} ===")
    print(f"Detected language: {info.language} ({info.language_probability:.0%})")
    print(f"Audio: {info.duration:.1f}s | Time: {elapsed:.1f}s | RTF: {elapsed / info.duration:.2f}")
    print(text[:300])