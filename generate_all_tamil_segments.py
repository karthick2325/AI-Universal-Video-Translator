import json
import subprocess
from pathlib import Path

from backend.services.tts_service import generate_tamil_audio

BASE_DIR = Path(__file__).resolve().parent

INPUT_FILE = BASE_DIR / "translated_text" / "translated_segments.json"
OUTPUT_DIR = BASE_DIR / "translated_audio" / "all_segments"

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

MAX_SPEED = 1.30
VOICE_NAME = "male_voice"

with open(INPUT_FILE, "r", encoding="utf-8") as file:
    data = json.load(file)

segments = data["segments"]

print(f"TOTAL SEGMENTS: {len(segments)}")
print("STARTING TAMIL AUDIO GENERATION...")

results = []

for index, segment in enumerate(segments, start=1):

    text = segment["translated_text"]
    start = float(segment["start"])
    end = float(segment["end"])
    target_duration = end - start

    if not text.strip() or target_duration <= 0:
        print(f"SKIPPED SEGMENT {index:03d}")
        continue

    raw_audio = OUTPUT_DIR / f"segment_{index:03d}_raw.wav"
    final_audio = OUTPUT_DIR / f"segment_{index:03d}.wav"

    generate_tamil_audio(
        text,
        VOICE_NAME,
        raw_audio
    )

    probe = subprocess.run(
        [
            "ffprobe", "-v", "error",
            "-show_entries", "format=duration",
            "-of", "default=noprint_wrappers=1:nokey=1",
            str(raw_audio)
        ],
        capture_output=True,
        text=True,
        check=True
    )

    original_duration = float(probe.stdout.strip())

    speed = min(
        MAX_SPEED,
        max(1.0, original_duration / target_duration)
    )

    subprocess.run(
        [
            "ffmpeg", "-y",
            "-i", str(raw_audio),
            "-filter:a", f"atempo={speed:.4f}",
            str(final_audio)
        ],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
        check=True
    )

    results.append({
        "segment": index,
        "start": start,
        "end": end,
        "target_duration": round(target_duration, 3),
        "original_audio_duration": round(original_duration, 3),
        "speed": round(speed, 3),
        "audio_file": str(final_audio.relative_to(BASE_DIR))
    })

    print(
        f"[{index}/{len(segments)}] "
        f"GENERATED | Speed: {speed:.2f}x"
    )

REPORT_FILE = OUTPUT_DIR / "generation_report.json"

with open(REPORT_FILE, "w", encoding="utf-8") as file:
    json.dump(results, file, ensure_ascii=False, indent=4)

print("\nALL SEGMENTS PROCESSED!")
print(f"GENERATED: {len(results)}")
print(f"REPORT: {REPORT_FILE}")