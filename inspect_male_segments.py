
import json
import wave
from pathlib import Path

json_path = Path("translated_text/translated_segments.json")
audio_dir = Path("translated_audio/male_segments")

with open(json_path, "r", encoding="utf-8") as f:
    data = json.load(f)

segments = data["segments"]

print("========== AUDIO TIMING INSPECTION ==========\n")

for i, segment in enumerate(segments, start=1):

    audio_path = audio_dir / f"segment_{i:03d}.wav"

    with wave.open(str(audio_path), "rb") as wav:
        audio_duration = wav.getnframes() / wav.getframerate()

    start = float(segment["start"])
    end = float(segment["end"])
    original_duration = end - start

    difference = audio_duration - original_duration

    print(f"Segment {i:03d}")
    print(f"Original timing : {start:.2f} - {end:.2f}")
    print(f"Original duration: {original_duration:.2f} sec")
    print(f"Male audio duration: {audio_duration:.2f} sec")
    print(f"Difference: {difference:+.2f} sec")
    print("-" * 45)

print("\nInspection completed!")
