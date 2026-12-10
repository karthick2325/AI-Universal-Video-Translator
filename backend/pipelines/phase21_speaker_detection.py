
import os

os.environ["HF_HUB_OFFLINE"] = "1"
os.environ["TRANSFORMERS_OFFLINE"] = "1"

import json
from pathlib import Path

import soundfile as sf
import torch
from huggingface_hub import scan_cache_dir
from pyannote.audio import Pipeline


def detect_speakers(audio_path, output_path):
    audio_path = Path(audio_path)
    output_path = Path(output_path)

    if not audio_path.is_file():
        raise FileNotFoundError(audio_path)

    output_path.parent.mkdir(parents=True, exist_ok=True)

    audio, sample_rate = sf.read(
        str(audio_path),
        dtype="float32"
    )

    if audio.ndim == 1:
        audio = audio[None, :]
    else:
        audio = audio.T

    waveform = torch.from_numpy(audio)

    cache = scan_cache_dir()

    repo = next(
        (
            item for item in cache.repos
            if item.repo_id == "pyannote/speaker-diarization-community-1"
        ),
        None
    )

    if repo is None:
        raise RuntimeError("Local Pyannote speaker model not found.")

    model_path = Path(
        list(repo.revisions)[0].snapshot_path
    )

    pipeline = Pipeline.from_pretrained(str(model_path))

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
