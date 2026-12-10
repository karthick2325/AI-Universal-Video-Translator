import json
import wave
from pathlib import Path
job_id = "c37f58287899489ea06c9a30f1ccd20f"
base = Path(".")
folder = base / "translated_audio" / "pipeline_jobs" / job_id / "optimized_segments"
source = base / "translated_text" / f"{job_id}_translated_optimized.json"
data = json.load(open(source, encoding="utf-8"))
print("ID | VIDEO TIME | NEW AUDIO | DIFFERENCE")
print("-" * 60)
for item in data:
    if item["segment_id"] not in {1, 6, 13, 22, 27, 30}:
        continue
    audio_path = folder / f"segment_{item['segment_id']:03d}.wav"
    with wave.open(str(audio_path), "rb") as audio:
        duration = audio.getnframes() / audio.getframerate()
    video_duration = item["end"] - item["start"]
    print(
        f"{item['segment_id']:03d} | "
        f"{video_duration:.2f}s | "
        f"{duration:.2f}s | "
        f"{duration-video_duration:+.2f}s"
    )
