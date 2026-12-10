import json
import subprocess
from pathlib import Path

from backend.services.tts_service import generate_tamil_audio

BASE = Path(__file__).resolve().parent

INPUT = BASE / "translated_text" / "translated_segments_shortened.json"
OUTPUT = BASE / "translated_audio" / "corrected_segments"

OUTPUT.mkdir(parents=True, exist_ok=True)

with open(INPUT, "r", encoding="utf-8") as f:
    data = json.load(f)

for number in [13, 22, 27, 30]:
    segment = data["segments"][number - 1]

    raw = OUTPUT / f"segment_{number:03d}_raw.wav"
    final = OUTPUT / f"segment_{number:03d}.wav"

    generate_tamil_audio(
        segment["translated_text"],
        "male_voice",
        raw
    )

    result = subprocess.run(
        [
            "ffprobe", "-v", "error",
            "-show_entries", "format=duration",
            "-of", "default=noprint_wrappers=1:nokey=1",
            str(raw)
        ],
        capture_output=True,
        text=True,
        check=True
    )

    original_duration = float(result.stdout.strip())
    target = float(segment["end"]) - float(segment["start"])
    speed = min(1.30, max(1.0, original_duration / target))

    subprocess.run(
        [
            "ffmpeg", "-y", "-i", str(raw),
            "-filter:a", f"atempo={speed:.4f}",
            str(final)
        ],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
        check=True
    )

    print(
        f"SEGMENT {number}: Target={target:.2f}s | "
        f"Original={original_duration:.2f}s | "
        f"Speed={speed:.2f}x"
    )

print("\nFOUR CORRECTED AUDIO FILES GENERATED!")