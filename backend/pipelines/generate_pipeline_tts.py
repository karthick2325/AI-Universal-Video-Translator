from pathlib import Path
import json
from backend.services.tts_service import generate_tamil_audio
JOB_ID = "c37f58287899489ea06c9a30f1ccd20f"
BASE_DIR = Path(__file__).resolve().parents[2]
TRANSLATION_FILE = (
    BASE_DIR / "translated_text" /
    f"{JOB_ID}_translated.json"
)
OUTPUT_DIR = (
    BASE_DIR / "translated_audio" /
    "pipeline_jobs" / JOB_ID
)
VOICE_NAME = "male_voice"
def generate_all_segments():
    if not TRANSLATION_FILE.exists():
        raise FileNotFoundError(TRANSLATION_FILE)
    with open(TRANSLATION_FILE, "r", encoding="utf-8") as file:
        segments = json.load(file)
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    manifest = []
    failed_segments = []
    print(f"Total segments: {len(segments)}")
    print(f"Selected voice: {VOICE_NAME}")
    print("Starting Tamil audio generation...\n")
    for index, segment in enumerate(segments, start=1):
        segment_id = segment["segment_id"]
        text = segment["translated_text"].strip()
        output_path = (
            OUTPUT_DIR / f"segment_{segment_id:03d}.wav"
        )
        try:
            generate_tamil_audio(
                text,
                VOICE_NAME,
                output_path
            )
            manifest.append({
                "segment_id": segment_id,
                "start": segment["start"],
                "end": segment["end"],
                "original_text": segment["original_text"],
                "translated_text": text,
                "audio_path": str(output_path),
                "status": "success"
            })
            print(
                f"[{index}/{len(segments)}] "
                f"Segment {segment_id:03d} generated"
            )
        except Exception as error:
            failed_segments.append({
                "segment_id": segment_id,
                "error": str(error)
            })
            print(
                f"[{index}/{len(segments)}] "
                f"Segment {segment_id:03d} FAILED: {error}"
            )
    manifest_path = OUTPUT_DIR / "audio_manifest.json"
    with open(manifest_path, "w", encoding="utf-8") as file:
        json.dump(manifest, file, ensure_ascii=False, indent=4)
    print("\n========== TTS GENERATION REPORT ==========")
    print(f"Total segments: {len(segments)}")
    print(f"Successful: {len(manifest)}")
    print(f"Failed: {len(failed_segments)}")
    print(f"Output folder: {OUTPUT_DIR}")
    print(f"Manifest: {manifest_path}")
    if failed_segments:
        print("\nFailed segment details:")
        print(json.dumps(failed_segments, indent=4))
    if not failed_segments:
        print("\nALL TAMIL AUDIO SEGMENTS GENERATED SUCCESSFULLY!")
if __name__ == "__main__":
    generate_all_segments()
