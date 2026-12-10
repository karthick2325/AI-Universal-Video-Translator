import subprocess
import wave
from pathlib import Path
job_id = "c37f58287899489ea06c9a30f1ccd20f"
job = Path("translated_audio/pipeline_jobs") / job_id
optimized = job / "optimized_segments"
work = job / "assembly_work"
work.mkdir(parents=True, exist_ok=True)
special = {1, 6, 13, 22, 27, 30}
for sid in [3, 12, 26, 27, 35, 36, 37]:
    if sid == 27:
        source = optimized / "segment_027.wav"
    else:
        source = job / f"segment_{sid:03d}.wav"
    if not source.exists():
        raise FileNotFoundError(source)
    with wave.open(str(source), "rb") as audio:
        duration = audio.getnframes() / audio.getframerate()
    target = 5.0 if sid == 3 else (
        10.0 if sid == 12 else (
            7.0 if sid == 26 else (
                6.0 if sid in [27, 35] else (
                    9.0 if sid == 36 else 2.0
                )
            )
        )
    )
    safe_duration = target - 0.05
    tempo = duration / safe_duration
    output = work / f"segment_{sid:03d}_adjusted.wav"
    command = [
        "ffmpeg", "-y",
        "-i", str(source),
        "-af", f"atempo={tempo:.6f}",
        "-ar", "16000",
        "-ac", "1",
        str(output)
    ]
    print(f"Processing {sid:03d}: tempo={tempo:.3f}")
    subprocess.run(command, check=True, capture_output=True, text=True)
    with wave.open(str(output), "rb") as audio:
        new_duration = audio.getnframes() / audio.getframerate()
    print(f"  {duration:.2f}s -> {new_duration:.2f}s")
print("\n7 SEGMENTS ADJUSTED SUCCESSFULLY")
print("Output:", work)
