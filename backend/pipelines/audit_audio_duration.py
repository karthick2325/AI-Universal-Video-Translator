import json
import wave
from pathlib import Path
folder = Path(
    r"translated_audio\pipeline_jobs\c37f58287899489ea06c9a30f1ccd20f"
)
manifest = json.load(
    open(folder / "audio_manifest.json", encoding="utf-8")
)
print("ID | VIDEO TIME | AUDIO DURATION | DIFFERENCE")
print("-" * 65)
for item in manifest:
    with wave.open(item["audio_path"], "rb") as audio:
        duration = audio.getnframes() / audio.getframerate()
    video_time = item["end"] - item["start"]
    difference = duration - video_time
    print(
        f"{item['segment_id']:03d} | "
        f"{item['start']:.2f}-{item['end']:.2f} | "
        f"{duration:.2f}s | "
        f"{difference:+.2f}s"
    )
