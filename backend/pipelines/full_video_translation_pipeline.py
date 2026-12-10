
import json
import subprocess
from pathlib import Path

from config import AUDIO_DIR, OUTPUT_DIR

from backend.pipelines.video_translation_pipeline import (
    run_video_pipeline,
)

from backend.pipelines.phase21_speaker_detection import (
    detect_speakers,
)

from backend.services.voice_characteristics_analyzer import (
    analyze_speakers,
)

from backend.services.language_registry import get_available_voices

from backend.services.universal_tts_service import generate_audio
from backend.services.dynamic_timeline_service import assemble_timeline
from backend.services.subtitle_service import generate_srt


def send_progress(callback, percent, message):
    if callback is not None:
        callback(percent, message)


def calculate_overlap(start1, end1, start2, end2):
    return max(
        0.0,
        min(end1, end2) - max(start1, start2)
    )


def select_voice(assigned_voice, available_voices, fallback_voice=None):
    if assigned_voice in available_voices:
        return assigned_voice

    if "default_voice" in available_voices:
        return "default_voice"

    if fallback_voice in available_voices:
        return fallback_voice

    return next(iter(available_voices))


def run_full_video_translation(
    video_path,
    target_language,
    voice_name=None,
    progress_callback=None
):
    video_path = Path(video_path)

    if not video_path.is_file():
        raise FileNotFoundError(f"Video not found: {video_path}")

    # STEP 1: Transcription and translation
    send_progress(
        progress_callback,
        5,
        "Extracting audio, detecting language and translating..."
    )

    job = run_video_pipeline(video_path, target_language)

    job_id = job["job_id"]
    video_duration = float(job["video_info"]["duration"])

    job_dir = AUDIO_DIR / "pipeline_jobs" / job_id
    job_dir.mkdir(parents=True, exist_ok=True)

    send_progress(
        progress_callback,
        30,
        "Transcription and translation completed."
    )

    # STEP 2: Speaker detection
    send_progress(
        progress_callback,
        33,
        "Detecting speakers..."
    )

    diarization_path = job_dir / "speaker_segments.json"

    detect_speakers(
        audio_path=job["audio_path"],
        output_path=diarization_path
    )

    # STEP 3: Male/Female voice analysis
    send_progress(
        progress_callback,
        38,
        "Analyzing speaker voice characteristics..."
    )

    voice_analysis = analyze_speakers(
        audio_path=job["audio_path"],
        diarization_path=diarization_path
    )

    diarization = json.loads(
        diarization_path.read_text(encoding="utf-8")
    )

    voice_mapping = {
        speaker: details["assigned_voice"]
        for speaker, details in voice_analysis.items()
    }

    # STEP 4: Load translated segments
    with open(job["translated_path"], "r", encoding="utf-8") as file:
        translated_segments = json.load(file)

    if not translated_segments:
        raise ValueError("No translated segments were generated.")

    # STEP 5: Get available target-language voices
    available_voices = get_available_voices(target_language)

    if not available_voices:
        raise ValueError(
            f"No offline Piper voice model is installed for {target_language}."
        )

    # STEP 6: Assign speaker and voice to each translated segment
    speaker_intervals = diarization["segments"]

    for segment in translated_segments:
        start = float(segment["start"])
        end = float(segment["end"])

        overlap_by_speaker = {}

        for interval in speaker_intervals:
            speaker = interval["speaker"]

            overlap = calculate_overlap(
                start,
                end,
                float(interval["start"]),
                float(interval["end"])
            )

            overlap_by_speaker[speaker] = (
                overlap_by_speaker.get(speaker, 0.0) + overlap
            )

        assigned_speaker = "UNKNOWN"

        if overlap_by_speaker:
            best_speaker = max(
                overlap_by_speaker,
                key=overlap_by_speaker.get
            )

            if overlap_by_speaker[best_speaker] >= 0.15:
                assigned_speaker = best_speaker

        requested_voice = voice_mapping.get(
            assigned_speaker,
            "default_voice"
        )

        selected_voice = select_voice(
            requested_voice,
            available_voices,
            voice_name
        )

        segment["speaker"] = assigned_speaker
        segment["voice"] = selected_voice

    # STEP 7: Save speaker-assigned translations
    assigned_path = job_dir / "speaker_assigned_translations.json"

    assigned_path.write_text(
        json.dumps(
            translated_segments,
            ensure_ascii=False,
            indent=4
        ),
        encoding="utf-8"
    )

    # STEP 8: Generate translated subtitles
    send_progress(
        progress_callback,
        42,
        "Generating translated subtitles..."
    )

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    subtitle_path = (
        OUTPUT_DIR /
        f"{job_id}_{target_language}_translated.srt"
    )

    generate_srt(
        translated_segments=translated_segments,
        output_path=subtitle_path
    )

    # STEP 9: Generate speaker-based translated audio
    timeline_segments = []

    total = len(translated_segments)

    for index, segment in enumerate(translated_segments, start=1):

        text = segment["translated_text"].strip()

        if not text:
            continue

        selected_voice = segment["voice"]

        audio_path = (
            job_dir /
            "segments" /
            f"segment_{index:04d}.wav"
        )

        generate_audio(
            text=text,
            language=target_language,
            voice_name=selected_voice,
            output_path=audio_path
        )

        timeline_segments.append({
            "audio_path": str(audio_path),
            "start": float(segment["start"]),
            "end": float(segment["end"])
        })

        progress = 42 + int((index / total) * 38)

        send_progress(
            progress_callback,
            progress,
            f"Generating speaker voices: {index}/{total}"
        )

        print(
            f"Segment {index}/{total} | "
            f"Speaker: {segment['speaker']} | "
            f"Voice: {selected_voice}"
        )

    if not timeline_segments:
        raise ValueError("No translated audio segments were generated.")

    # STEP 10: Assemble translated audio timeline
    send_progress(
        progress_callback,
        82,
        "Assembling translated audio timeline..."
    )

    full_audio_path = job_dir / "translated_timeline.wav"

    assemble_timeline(
        segments=timeline_segments,
        video_duration=video_duration,
        output_path=full_audio_path
    )

    # STEP 11: Export final translated video
    send_progress(
        progress_callback,
        90,
        "Exporting final translated video..."
    )

    output_video = (
        OUTPUT_DIR /
        f"{job_id}_{target_language}_translated.mp4"
    )

    command = [
        "ffmpeg",
        "-y",
        "-i", str(video_path),
        "-i", str(full_audio_path),
        "-map", "0:v:0",
        "-map", "1:a:0",
        "-c:v", "copy",
        "-c:a", "aac",
        "-b:a", "192k",
        "-af", "apad",
        "-t", str(video_duration),
        "-movflags", "+faststart",
        str(output_video)
    ]

    subprocess.run(command, check=True)

    send_progress(
        progress_callback,
        100,
        "Video translation completed successfully!"
    )

    return {
        **job,
        "voice_mapping": voice_mapping,
        "voice_analysis": voice_analysis,
        "assigned_translations_path": str(assigned_path),
        "translated_audio_path": str(full_audio_path),
        "subtitle_path": str(subtitle_path),
        "output_video_path": str(output_video),
        "status": "completed"
    }
