
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent

UPLOAD_DIR = BASE_DIR / "uploads"
AUDIO_DIR = BASE_DIR / "extracted_audio"
OUTPUT_DIR = BASE_DIR / "output_videos"

for folder in [UPLOAD_DIR, AUDIO_DIR, OUTPUT_DIR]:
    folder.mkdir(parents=True, exist_ok=True)

FFMPEG = "ffmpeg"
FFPROBE = "ffprobe"
