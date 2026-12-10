import json
import subprocess
from pathlib import Path

BASE = Path(__file__).resolve().parent

DATA_FILE = BASE / "translated_text" / "translated_segments_shortened.json"
OLD_AUDIO = BASE / "translated_audio" / "all_segments"
NEW_AUDIO = BASE / "translated_audio" / "corrected_segments"
TEMP_DIR = BASE / "translated_audio" / "assembly_temp"
OUTPUT = BASE / "translated_audio" / "full_tamil_audio.wav"

TEMP_DIR.mkdir(parents=True, exist_ok=True)

with open(DATA_FILE, "r", encoding="utf-8") as f:
    segments = json.load(f)["segments"]

corrected = {13, 22, 27, 30}
clips = []
cursor = 0.0


def run(command):
    subprocess.run(command, check=True)


def make_silence(duration, output):
    run([
        "ffmpeg", "-y",
        "-f", "lavfi",
        "-i", "anullsrc=r=22050:cl=mono",
        "-t", str(duration),
        "-c:a", "pcm_s16le",
        str(output)
    ])


for index, segment in enumerate(segments, start=1):
    start = float(segment["start"])
    end = float(segment["end"])
    duration = end - start

    if duration <= 0:
        raise ValueError(f"Invalid duration: segment {index}")

    if start < cursor - 0.05:
        raise ValueError(f"Timeline overlap at segment {index}")

    if start > cursor + 0.05:
        silence = TEMP_DIR / f"silence_{index:03d}.wav"
        make_silence(start - cursor, silence)
        clips.append(silence)

    if index in corrected:
        source = NEW_AUDIO / f"segment_{index:03d}.wav"
    else:
        source = OLD_AUDIO / f"segment_{index:03d}.wav"

    if not source.exists():
        raise FileNotFoundError(source)

    normalized = TEMP_DIR / f"part_{index:03d}.wav"

    probe = subprocess.run([
        "ffprobe", "-v", "error",
        "-show_entries", "format=duration",
        "-of", "default=noprint_wrappers=1:nokey=1",
        str(source)
    ], capture_output=True, text=True, check=True)

    actual_duration = float(probe.stdout.strip())

    if actual_duration > duration + 0.15:
        raise ValueError(
            f"Segment {index} is too long: "
            f"{actual_duration:.2f}s / {duration:.2f}s"
        )

    run([
        "ffmpeg", "-y",
        "-i", str(source),
        "-af", f"aresample=22050,apad,atrim=duration={duration:.4f}",
        "-ar", "22050",
        "-ac", "1",
        "-c:a", "pcm_s16le",
        str(normalized)
    ])

    clips.append(normalized)
    cursor = end

concat_file = TEMP_DIR / "concat_list.txt"

with open(concat_file, "w", encoding="utf-8") as f:
    for clip in clips:
        f.write(f"file '{clip.as_posix()}'\n")

run([
    "ffmpeg", "-y",
    "-f", "concat",
    "-safe", "0",
    "-i", str(concat_file),
    "-c:a", "pcm_s16le",
    str(OUTPUT)
])

print("\nTAMIL AUDIO ASSEMBLY COMPLETED!")
print("OUTPUT:", OUTPUT)
print("SEGMENTS:", len(segments))