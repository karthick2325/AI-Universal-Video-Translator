
from faster_whisper import WhisperModel
import json
import os

audio_path = (
    r"extracted_audio\06498d5a2db442b999cebe493cd02c88.wav"
)

print("Loading Whisper model...")

model = WhisperModel(
    "tiny",
    device="cpu",
    compute_type="int8"
)

print("Generating word-level timestamps...")

segments, info = model.transcribe(
    audio_path,
    word_timestamps=True,
    vad_filter=False
)

word_data = []

for segment in segments:
    if segment.words:
        for word in segment.words:
            word_data.append({
                "start": round(word.start, 3),
                "end": round(word.end, 3),
                "word": word.word.strip()
            })

os.makedirs("transcripts", exist_ok=True)

output_path = "transcripts/word_timestamps.json"

with open(output_path, "w", encoding="utf-8") as f:
    json.dump(word_data, f, indent=4, ensure_ascii=False)

print("\nWORD TIMESTAMPS GENERATED!")
print("Total words:", len(word_data))
print("Saved:", output_path)

print("\nWORDS FROM 205 TO 213 SECONDS:")

for item in word_data:
    if item["start"] >= 205 and item["start"] <= 213:
        print(item)
