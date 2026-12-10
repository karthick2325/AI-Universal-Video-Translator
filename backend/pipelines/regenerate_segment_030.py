from pathlib import Path
import json
from backend.services.tts_service import generate_tamil_audio
job_id = "c37f58287899489ea06c9a30f1ccd20f"
base = Path(".")
source = base / "translated_text" / f"{job_id}_translated_optimized.json"
output = base / "translated_audio" / "pipeline_jobs" / job_id / "optimized_segments" / "segment_030_revised.wav"
data = json.load(open(source, encoding="utf-8"))
item = next(x for x in data if x["segment_id"] == 30)
print("Tamil text:", item["translated_text"])
generate_tamil_audio(
    item["translated_text"],
    "male_voice",
    output
)
print("New audio generated:", output)
