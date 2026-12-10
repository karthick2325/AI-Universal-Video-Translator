
import json
import subprocess
import wave
from pathlib import Path

json_path = Path("translated_text/translated_segments.json")
audio_dir = Path("translated_audio/male_segments")
output_dir = Path("translated_audio/male_sync_temp")

output_dir.mkdir(parents=True, exist_ok=True)

with open(json_path, "r", encoding="utf-8") as f:
    segments = json.load(f)["segments"]

def get_duration(path):
    with wave.open(str(path), "rb") as wav:
        return wav.getnframes() / wav.getframerate()

def make_atempo(speed):
    # FFmpeg atempo supports values from 0.5 to 2.0 per filter
    filters = []
    while speed > 2.0:
        filters.append("atempo=2.0")
        speed /= 2.0
    while speed < 0.5:
        filters.append("atempo=0.5")
        speed /= 0.5
    filters.append(f"atempo={speed:.8f}")
    return ",".join(filters)

print("Starting segment synchronization...\n")

for i, segment in enumerate(segments, start=1):
    source = audio_dir / f"segment_{i:03d}.wav"
    output = output_dir / f"segment_{i:03d}_sync.wav"

    target_duration = float(segment["end"]) - float(segment["start"])
    source_duration = get_duration(source)

    if source_duration > target_duration:
        speed = source_duration / target_duration

        # Avoid extreme speed changes; flag for later review
        if speed > 1.25:
            print(
                f"WARNING Segment {i:03d}: "
                f"needs {speed:.2f}x speed. Review recommended."
            )

        audio_filter = make_atempo(speed)
        filter_complex = (
            f"[0:a]{audio_filter},"
            f"apad=whole_dur={target_duration},"
            f"atrim=duration={target_duration}[out]"
        )
    else:
        filter_complex = (
            f"[0:a]apad=whole_dur={target_duration},"
            f"atrim=duration={target_duration}[out]"
        )

    subprocess.run(
        [
            "ffmpeg", "-y",
            "-i", str(source),
            "-filter_complex", filter_complex,
            "-map", "[out]",
            "-ar", "22050",
            "-ac", "1",
            "-c:a", "pcm_s16le",
            str(output)
        ],
        check=True,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL
    )

    print(
        f"[{i}/{len(segments)}] "
        f"Segment {i:03d}: {source_duration:.2f}s "
        f"-> {target_duration:.2f}s"
    )

print("\nAll segments synchronized to their target durations.")
print("Output folder:", output_dir)
