
import json
import subprocess
from pathlib import Path

json_path = Path("translated_text/translated_segments.json")
audio_dir = Path("translated_audio/male_sync_temp")
output_file = Path("translated_audio/male_synchronized.wav")

with open(json_path, "r", encoding="utf-8") as f:
    segments = json.load(f)["segments"]

inputs = []
filters = []

for i, segment in enumerate(segments):
    audio = audio_dir / f"segment_{i+1:03d}_sync.wav"

    if not audio.exists():
        raise FileNotFoundError(audio)

    inputs.extend(["-i", str(audio)])

    start_ms = round(float(segment["start"]) * 1000)

    filters.append(
        f"[{i}:a]adelay={start_ms}:all=1[a{i}]"
    )

mix_inputs = "".join(f"[a{i}]" for i in range(len(segments)))

filter_complex = (
    ";".join(filters)
    + ";"
    + mix_inputs
    + f"amix=inputs={len(segments)}:duration=longest:normalize=0,"
      "alimiter=limit=0.95[out]"
)

command = [
    "ffmpeg", "-y",
    *inputs,
    "-filter_complex", filter_complex,
    "-map", "[out]",
    "-ar", "22050",
    "-ac", "1",
    "-c:a", "pcm_s16le",
    str(output_file)
]

print("Merging all male Tamil segments...")

subprocess.run(command, check=True)

print("\nMale Tamil audio created successfully!")
print("Output:", output_file)
