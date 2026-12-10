import json
import wave
from pathlib import Path

JSON_FILE = Path("translated_text/translated_segments.json")
AUDIO_DIR = Path("translated_audio/segments")

with open(JSON_FILE, "r", encoding="utf-8") as file:
    data = json.load(file)

print("\nAUDIO TIMING ANALYSIS\n")

for index, segment in enumerate(data["segments"], start=1):

    audio_file = AUDIO_DIR / f"segment_{index:03d}.wav"

    if not audio_file.exists():
        print(f"Missing audio: {audio_file}")
        continue

    with wave.open(str(audio_file), "rb") as wav:
        audio_duration = wav.getnframes() / wav.getframerate()

    original_duration = segment["end"] - segment["start"]

    difference = audio_duration - original_duration

    print(f"\nSegment {index}")
    print(f"Original duration : {original_duration:.2f} sec")
    print(f"Tamil audio       : {audio_duration:.2f} sec")
    print(f"Difference        : {difference:+.2f} sec")

print("\nTIMING ANALYSIS COMPLETED!")