
from faster_whisper import WhisperModel
from pathlib import Path

# Load a small multilingual model
model = WhisperModel(
    "tiny",
    device="cpu",
    compute_type="int8"
)


def transcribe_audio(audio_path):
    audio_path = Path(audio_path)

    if not audio_path.exists():
        raise FileNotFoundError(f"Audio not found: {audio_path}")

    segments, info = model.transcribe(
        str(audio_path),
        beam_size=1,
        vad_filter=True
    )

    transcript = []

    for segment in segments:
        transcript.append({
            "start": round(segment.start, 2),
            "end": round(segment.end, 2),
            "text": segment.text.strip()
        })

    return {
        "language": info.language,
        "language_probability": round(
            info.language_probability, 3
        ),
        "segments": transcript
    }
