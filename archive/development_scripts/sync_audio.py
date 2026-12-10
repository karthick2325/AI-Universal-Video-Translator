import json
import wave
import subprocess
from pathlib import Path

INPUT_JSON = Path("translated_text/translated_segments.json")
INPUT_AUDIO_DIR = Path("translated_audio/segments")

TEMP_DIR = Path("translated_audio/synchronized_segments")
OUTPUT_FILE = Path("translated_audio/tamil_synchronized.wav")

SAMPLE_RATE = 22050
CHANNELS = 1
SAMPLE_WIDTH = 2

MAX_SPEED = 1.25

TEMP_DIR.mkdir(parents=True, exist_ok=True)

with open(INPUT_JSON, "r", encoding="utf-8") as file:
    data = json.load(file)

segments = data["segments"]

print("\nBALANCED AUDIO SYNCHRONIZATION STARTED\n")

# Build audio segments with controlled speed adjustment
processed_segments = []

for index, segment in enumerate(segments, start=1):

    input_file = INPUT_AUDIO_DIR / f"segment_{index:03d}.wav"
    output_file = TEMP_DIR / f"segment_{index:03d}.wav"

    if not input_file.exists():
        raise FileNotFoundError(f"Missing audio: {input_file}")

    # Original audio duration
    with wave.open(str(input_file), "rb") as wav:
        original_audio_duration = (
            wav.getnframes() / wav.getframerate()
        )

    # Available time until the next segment
    if index < len(segments):
        next_start = segments[index]["start"]
    else:
        next_start = segment["end"]

    available_duration = max(
        0.1,
        next_start - segment["start"]
    )

    # Speed up only when necessary, maximum 1.25x
    speed = 1.0

    if original_audio_duration > available_duration:
        speed = min(
            MAX_SPEED,
            original_audio_duration / available_duration
        )

    print(
        f"Segment {index}/{len(segments)} | "
        f"Speed adjustment: {speed:.2f}x"
    )

    command = [
        "ffmpeg",
        "-y",
        "-i", str(input_file),
        "-af", f"atempo={speed:.4f}",
        "-ac", str(CHANNELS),
        "-ar", str(SAMPLE_RATE),
        "-c:a", "pcm_s16le",
        str(output_file)
    ]

    subprocess.run(
        command,
        capture_output=True,
        text=True,
        check=True
    )

    with wave.open(str(output_file), "rb") as wav:
        processed_duration = wav.getnframes() / wav.getframerate()

    processed_segments.append({
        "start": segment["start"],
        "file": output_file,
        "duration": processed_duration
    })

print("\nCombining synchronized audio segments...\n")

# Create one continuous WAV timeline without overlapping speech
cursor = 0.0
total_frames = 0

with wave.open(str(OUTPUT_FILE), "wb") as final_wav:

    final_wav.setnchannels(CHANNELS)
    final_wav.setsampwidth(SAMPLE_WIDTH)
    final_wav.setframerate(SAMPLE_RATE)

    for index, item in enumerate(processed_segments, start=1):

        desired_start = item["start"]

        # If previous speech runs longer, delay this segment
        actual_start = max(desired_start, cursor)

        delay = actual_start - cursor

        if delay > 0:
            silence_frames = round(delay * SAMPLE_RATE)
            silence = b"\x00" * (
                silence_frames * CHANNELS * SAMPLE_WIDTH
            )
            final_wav.writeframes(silence)
            total_frames += silence_frames

        with wave.open(str(item["file"]), "rb") as segment_wav:
            audio_frames = segment_wav.readframes(
                segment_wav.getnframes()
            )

        final_wav.writeframes(audio_frames)

        segment_frames = len(audio_frames) // (
            CHANNELS * SAMPLE_WIDTH
        )

        total_frames += segment_frames
        cursor = actual_start + item["duration"]

        print(
            f"Placed segment {index}/{len(processed_segments)} "
            f"at {actual_start:.2f} sec"
        )

final_duration = total_frames / SAMPLE_RATE

print("\nSYNCHRONIZATION COMPLETED!")
print("Output:", OUTPUT_FILE)
print(f"Final audio duration: {final_duration:.2f} seconds")