import json
from pathlib import Path
from backend.services.tts_service import generate_tamil_audio
job_id = "c37f58287899489ea06c9a30f1ccd20f"
source = Path("translated_text") / f"{job_id}_translated_optimized.json"
data = json.load(open(source, encoding="utf-8"))
for item in data:
    if item["segment_id"] == 30:
        item["translated_text"] = "வேடிக்கையானவை, சுவாரஸ்யமானவை."
        print("Updated:", item["translated_text"])
with open(source, "w", encoding="utf-8") as file:
    json.dump(data, file, ensure_ascii=False, indent=4)
output = (
    Path("translated_audio/pipeline_jobs")
    / job_id
    / "optimized_segments"
    / "segment_030_revised_v2.wav"
)
generate_tamil_audio(
    "வேடிக்கையானவை, சுவாரஸ்யமானவை.",
    "male_voice",
    output
)
print("New audio:", output)
