
import json
from pathlib import Path

import soundfile as sf
import torch
from pyannote.audio import Pipeline


def detect_speakers(audio_path, output_path):
    audio_path = Path(audio_path)
    output_path = Path(output_path)

    if not audio_path.is_file():
        raise FileNotFoundError(audio_path)

    output_path.parent.mkdir(parents=True, exist_ok=True)

    # Load Pyannote model directly from the project directory
    project_root = Path(__file__).resolve().parents[2]

    model_path = (
        project_root
        / "ai_models"
        / "speaker_diarization"
        / "speaker-diarization-community-1"
    )

    if not (model_path / "config.yaml").is_file():
        raise FileNotFoundError(
            f"Pyannote model configuration not found: {model_path}"
        )

    audio, sample_rate = sf.read(
        str(audio_path),
        dtype="float32"
    )

    if audio.ndim == 1:
        audio = audio[None, :]
    else:
        audio = audio.T

    waveform = torch.from_numpy(audio)

    print(f"Loading local Pyannote model: {model_path}")

    pipeline = Pipeline.from_pretrained(str(model_path))

    if pipeline is None:
        raise RuntimeError("Failed to load local Pyannote model.")

    result = pipeline({
        "waveform": waveform,
        "sample_rate": sample_rate
    })

    speaker_data = []

    diarization = result.speaker_diarization

    for segment, track, speaker in diarization.itertracks(
        yield_label=True
    ):
        speaker_data.append({
            "start": round(segment.start, 3),
            "end": round(segment.end, 3),
            "speaker": str(speaker)
        })

    speakers = sorted({
        item["speaker"] for item in speaker_data
    })

    data = {
        "speaker_count": len(speakers),
        "speakers": speakers,
        "segments": speaker_data
    }

    output_path.write_text(
        json.dumps(data, indent=4),
        encoding="utf-8"
    )

    return data
