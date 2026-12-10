import json
import subprocess
from pathlib import Path
job_id = "c37f58287899489ea06c9a30f1ccd20f"
base = Path(".")
job = base / "translated_audio" / "pipeline_jobs" / job_id
optimized = job / "optimized_segments"
work = job / "assembly_work"
data = json.load(open(
    base / "translated_text" / f"{job_id}_translated_optimized.json",
    encoding="utf-8"
))
special = {1, 6, 13, 22, 27, 30}
adjusted = {3, 12, 26, 27, 35, 36, 37}
command = ["ffmpeg", "-y"]
filters = []
for index, item in enumerate(data):
    sid = item["segment_id"]
    if sid in adjusted:
        source = work / f"segment_{sid:03d}_adjusted.wav"
    elif sid == 30:
        source = optimized / "segment_030_final.wav"
    elif sid in special:
        source = optimized / f"segment_{sid:03d}.wav"
    else:
        source = job / f"segment_{sid:03d}.wav"
    if not source.exists():
        raise FileNotFoundError(source)
    command += ["-i", str(source)]
    delay = round(item["start"] * 1000)
    filters.append(
        f"[{index}:a]adelay={delay}|{delay},"
        f"aresample=16000[a{index}]"
    )
inputs = "".join(f"[a{i}]" for i in range(len(data)))
filters.append(
    f"{inputs}amix=inputs={len(data)}:"
    "duration=longest:dropout_transition=0:normalize=0,"
    "apad,atrim=duration=242.433333,"
    "asetpts=PTS-STARTPTS[out]"
)
output = job / "full_tamil_timeline_v2.wav"
command += [
    "-filter_complex", ";".join(filters),
    "-map", "[out]",
    "-ar", "16000",
    "-ac", "1",
    "-c:a", "pcm_s16le",
    str(output)
]
print("Assembling 37 Tamil audio segments...")
subprocess.run(command, check=True)
print("\nTIMELINE ASSEMBLY COMPLETED")
print("Output:", output)
