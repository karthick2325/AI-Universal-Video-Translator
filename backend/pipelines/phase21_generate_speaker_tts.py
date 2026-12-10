import json
from pathlib import Path
from backend.services.tts_service import generate_tamil_audio
BASE_DIR = Path(__file__).resolve().parents[2]
INPUT_FILE = (
    BASE_DIR
    / "translated_text"
    / "phase21_speaker_diarization"
    / "translated_speaker_segments.json"
)
OUTPUT_DIR = (
    BASE_DIR
    / "translated_audio"
    / "phase21_speaker_diarization"
    / "segments"
)
def main():
    print("\nPHASE 21 - SPEAKER-WISE TAMIL TTS")
    print("=" * 55)
    data = json.loads(INPUT_FILE.read_text(encoding="utf-8"))
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    success = 0
    failed = 0
    manifest = []
    for item in data["segments"]:
        segment_id = item["segment_id"]
        speaker = item["speaker"]
        voice = item["voice"]
        tamil_text = item["translated_text"]
        if voice == "unassigned":
            print(f"SKIPPED: Segment {segment_id} - no voice")
            continue
        output_path = OUTPUT_DIR / f"segment_{segment_id:03d}.wav"
        try:
            generate_tamil_audio(
                tamil_text,
                voice,
                output_path
            )
            manifest.append({
                "segment_id": segment_id,
                "start": item["start"],
                "end": item["end"],
                "speaker": speaker,
                "voice": voice,
                "text": tamil_text,
                "audio_file": str(output_path.relative_to(BASE_DIR))
            })
            success += 1
            print(f"SUCCESS: Segment {segment_id:03d} | {speaker} | {voice}")
        except Exception as error:
            failed += 1
            print(f"FAILED: Segment {segment_id:03d} | {error}")
    manifest_file = OUTPUT_DIR.parent / "audio_manifest.json"
    manifest_file.write_text(
        json.dumps(manifest, ensure_ascii=False, indent=4),
        encoding="utf-8"
    )
    print("\nTTS GENERATION SUMMARY")
    print("=" * 55)
    print("Successful:", success)
    print("Failed:", failed)
    print("Manifest:", manifest_file)
if __name__ == "__main__":
    main()
