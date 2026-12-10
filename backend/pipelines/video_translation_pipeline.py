
from pathlib import Path
import json
import uuid

from config import BASE_DIR, AUDIO_DIR

from backend.services.video_service import (
    get_video_info,
    extract_audio,
)


LANGUAGE_CODES = {
    "en": "English",
    "ta": "Tamil",
    "hi": "Hindi",
    "te": "Telugu",
    "ml": "Malayalam",
    "kn": "Kannada",
    "fr": "French",
    "es": "Spanish",
    "de": "German",
    "ja": "Japanese",
    "zh": "Chinese",
    "ar": "Arabic",
    "it": "Italian",
    "pt": "Portuguese",
}

def save_json(file_path, data):
    file_path = Path(file_path)
    file_path.parent.mkdir(parents=True, exist_ok=True)

    with open(file_path, "w", encoding="utf-8") as file:
        json.dump(
            data,
            file,
            ensure_ascii=False,
            indent=4
        )


def run_video_pipeline(video_path, target_language):
    """Extract, transcribe and batch-translate a video."""

    video_path = Path(video_path)

    if not video_path.exists():
        raise FileNotFoundError(
            f"Video not found: {video_path}"
        )

    video_info = get_video_info(video_path)

    if not video_info["has_audio"]:
        raise ValueError(
            "The uploaded video has no audio track."
        )

    job_id = uuid.uuid4().hex

    # STEP 1: Extract audio
    audio_path = AUDIO_DIR / f"{job_id}.wav"

    extract_audio(
        video_path,
        audio_path
    )

    # STEP 2: Transcribe audio
    from backend.services.speech_service import transcribe_audio

    transcription = transcribe_audio(audio_path)

    source_code = transcription["language"]

    source_language = LANGUAGE_CODES.get(source_code)

    if source_language is None:
        raise ValueError(
            f"Source language '{source_code}' is not supported yet."
        )

    # STEP 3: Validate target language
    from backend.services.gemini_translation_service import (
        translate_text_batch,
    )

    supported_languages = set(
        LANGUAGE_CODES.values()
    )

    if target_language not in supported_languages:
        raise ValueError(
            f"Target language '{target_language}' is not supported."
        )

    # STEP 4: Prepare transcript segments
    valid_segments = []

    for index, segment in enumerate(
        transcription["segments"],
        start=1
    ):

        original_text = segment["text"].strip()

        if not original_text:
            continue

        valid_segments.append({
            "segment_id": index,
            "start": segment["start"],
            "end": segment["end"],
            "original_text": original_text,
        })

    if not valid_segments:
        raise ValueError(
            "No valid speech segments found in the video."
        )

    # STEP 5: Batch translate using Gemini
    original_texts = [
        segment["original_text"]
        for segment in valid_segments
    ]

    translated_texts = translate_text_batch(
        texts=original_texts,
        target_language=target_language,
        source_language=source_language
    )

    if len(translated_texts) != len(valid_segments):
        raise RuntimeError(
            "Translation count does not match transcript segment count."
        )

    translated_segments = []

    for segment, translated_text in zip(
        valid_segments,
        translated_texts
    ):

        translated_segments.append({
            "segment_id": segment["segment_id"],
            "start": segment["start"],
            "end": segment["end"],
            "original_text": segment["original_text"],
            "translated_text": translated_text
        })

    print(
        f"Translation completed: "
        f"{len(translated_segments)} segments"
    )

    # STEP 6: Save job-specific files
    transcript_path = (
        BASE_DIR
        / "transcripts"
        / f"{job_id}_transcript.json"
    )

    translated_path = (
        BASE_DIR
        / "translated_text"
        / f"{job_id}_translated.json"
    )

    save_json(
        transcript_path,
        transcription
    )

    save_json(
        translated_path,
        translated_segments
    )

    # STEP 7: Return job details
    return {
        "job_id": job_id,
        "video_path": str(video_path),
        "audio_path": str(audio_path),
        "video_info": video_info,
        "source_language": source_language,
        "target_language": target_language,
        "total_segments": len(translated_segments),
        "transcript_path": str(transcript_path),
        "translated_path": str(translated_path),
        "status": "translation_completed"
    }
