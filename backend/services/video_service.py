
import json
import subprocess
from pathlib import Path

from config import FFMPEG, FFPROBE


def get_video_info(video_path):
    """Read video information using FFprobe."""

    command = [
        FFPROBE,
        "-v", "error",
        "-show_entries",
        "format=duration:stream=codec_type,width,height",
        "-of", "json",
        str(video_path)
    ]

    result = subprocess.run(
        command,
        capture_output=True,
        text=True,
        check=True
    )

    data = json.loads(result.stdout)

    streams = data.get("streams", [])
    video_stream = next(
        (s for s in streams if s.get("codec_type") == "video"),
        None
    )
    audio_stream = next(
        (s for s in streams if s.get("codec_type") == "audio"),
        None
    )

    if video_stream is None:
        raise ValueError("No video stream found.")

    duration = float(data.get("format", {}).get("duration", 0))

    return {
        "duration": round(duration, 2),
        "width": video_stream.get("width"),
        "height": video_stream.get("height"),
        "has_audio": audio_stream is not None
    }


def extract_audio(video_path, audio_path):
    """Extract audio as mono 16 kHz WAV."""

    command = [
        FFMPEG,
        "-y",
        "-i", str(video_path),
        "-vn",
        "-ac", "1",
        "-ar", "16000",
        "-c:a", "pcm_s16le",
        str(audio_path)
    ]

    subprocess.run(
        command,
        capture_output=True,
        text=True,
        check=True
    )

    return Path(audio_path)


def create_translated_video(video_path, audio_path, output_path):
    """Combine original video with translated Tamil audio."""

    command = [
        FFMPEG,
        "-y",
        "-i", str(video_path),
        "-i", str(audio_path),
        "-map", "0:v:0",
        "-map", "1:a:0",
        "-c:v", "copy",
        "-c:a", "aac",
        "-b:a", "192k",
        "-shortest",
        str(output_path)
    ]

    subprocess.run(
        command,
        capture_output=True,
        text=True,
        check=True
    )

    return Path(output_path)
