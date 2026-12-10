
import json
import subprocess
import shutil
from pathlib import Path

# Project paths
json_path = Path("translated_text/translated_segments.json")
model_path = Path(
    "ai_models/text_to_speech/tamil/ta_IN-rasa_male-medium.onnx"
)
output_dir = Path("translated_audio/male_segments")

# Check required files
if not json_path.exists():
    raise FileNotFoundError(f"Missing: {json_path}")

if not model_path.exists():
    raise FileNotFoundError(f"Missing: {model_path}")

if shutil.which("piper") is None:
    raise RuntimeError("Piper command not found. Check Piper installation.")

output_dir.mkdir(parents=True, exist_ok=True)

with open(json_path, "r", encoding="utf-8") as file:
    data = json.load(file)

segments = data["segments"]

print(f"Total segments: {len(segments)}")
print("Starting male Tamil voice generation...\n")

success = 0

for index, segment in enumerate(segments, start=1):
    text = segment["translated_text"].strip()

    text_path = output_dir / f"segment_{index:03d}.txt"
    audio_path = output_dir / f"segment_{index:03d}.wav"

    # Save Tamil text as UTF-8
    text_path.write_text(text, encoding="utf-8")

    print(f"[{index}/{len(segments)}] Generating male voice...")

    subprocess.run(
        [
            "piper",
            "--model", str(model_path),
            "--input_file", str(text_path),
            "--output_file", str(audio_path)
        ],
        check=True
    )

    if audio_path.exists() and audio_path.stat().st_size > 1000:
        success += 1
        print(f"Completed: {audio_path.name}\n")
    else:
        raise RuntimeError(f"Audio generation failed: {audio_path}")

print("\n========== GENERATION REPORT ==========")
print("Total segments:", len(segments))
print("Successfully generated:", success)
print("Output folder:", output_dir)
print("=======================================")
