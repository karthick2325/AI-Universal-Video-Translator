import json
import wave
from pathlib import Path
job_id = "c37f58287899489ea06c9a30f1ccd20f"
base = Path(".")
job = base / "translated_audio" / "pipeline_jobs" / job_id
original = job
optimized = job / "optimized_segments"
data = json.load(open(
    base / "translated_text" / f"{job_id}_translated_optimized.json",
    encoding="utf-8"
))
special = {1, 6, 13, 22, 27, 30}
print("FULL 37 SEGMENT AUDIO AUDIT")
print("-" * 85)
missing = []
overlong = []
for item in data:
    sid = item["segment_id"]
    if sid == 30:
        path = optimized / "segment_030_final.wav"
    elif sid in special:
        path = optimized / f"segment_{sid:03d}.wav"
    else:
        path = job / f"segment_{sid:03d}.wav"
    if not path.exists():
        missing.append((sid, str(path)))
        print(f"{sid:03d} | MISSING | {path}")
        continue
    with wave.open(str(path), "rb") as audio:
        duration = audio.getnframes() / audio.getframerate()
    slot = item["end"] - item["start"]
    difference = duration - slot
    if difference > 0.03:
        overlong.append((sid, duration, slot, difference))
    print(
        f"{sid:03d} | "
        f"{item['start']:7.2f}-{item['end']:7.2f} | "
        f"{duration:6.2f}s | "
        f"{difference:+6.2f}s"
    )
print("-" * 85)
print("Total segments:", len(data))
print("Missing audio:", len(missing))
print("Overlong audio:", len(overlong))
for item in overlong:
    print("OVERLONG:", item)
print("AUDIT STATUS:", "READY" if not missing else "MISSING FILES")
