import json
from pathlib import Path
from backend.services.tts_service import generate_tamil_audio
job_id = "c37f58287899489ea06c9a30f1ccd20f"
base = Path(__file__).resolve().parents[2]
source = base / "translated_text" / f"{job_id}_translated_optimized.json"
output_dir = (
    base / "translated_audio" /
    "pipeline_jobs" / job_id / "optimized_segments"
)
selected_ids = {1, 6, 13, 22, 27, 30}
with open(source, "r", encoding="utf-8") as file:
    segments = json.load(file)
output_dir.mkdir(parents=True, exist_ok=True)
success = 0
for item in segments:
    segment_id = item["segment_id"]
    if segment_id not in selected_ids:
        continue
    output_path = output_dir / f"segment_{segment_id:03d}.wav"
    generate_tamil_audio(
        item["translated_text"],
        "male_voice",
        output_path
    )
    success += 1
    print(f"[{success}/6] Segment {segment_id:03d} generated")
print("\nOPTIMIZED TTS COMPLETED")
print("Successful:", success)
print("Output:", output_dir)
