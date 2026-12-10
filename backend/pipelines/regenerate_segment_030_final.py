from pathlib import Path
from backend.services.tts_service import generate_tamil_audio
job_id = "c37f58287899489ea06c9a30f1ccd20f"
text = "மிகவும் சுவாரஸ்யமானவை!"
output = (
    Path("translated_audio/pipeline_jobs")
    / job_id
    / "optimized_segments"
    / "segment_030_final.wav"
)
generate_tamil_audio(text, "male_voice", output)
print("Text:", text)
print("Generated:", output)
