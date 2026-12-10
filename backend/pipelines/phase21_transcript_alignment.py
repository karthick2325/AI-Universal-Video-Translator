import json
from pathlib import Path
from backend.services.voice_characteristics_analyzer import analyze_speakers
BASE_DIR = Path(__file__).resolve().parents[2]
TRANSCRIPT_FILE = BASE_DIR / "transcripts" / "c37f58287899489ea06c9a30f1ccd20f_transcript.json"
DIARIZATION_FILE = BASE_DIR / "transcripts" / "phase21_speaker_diarization" / "speaker_segments.json"
AUDIO_FILE = BASE_DIR / "extracted_audio" / "phase21_diarization_source.wav"
OUTPUT_FILE = BASE_DIR / "transcripts" / "phase21_speaker_diarization" / "aligned_transcript_auto_voice.json"
def calculate_overlap(start1, end1, start2, end2):
    return max(0.0, min(end1, end2) - max(start1, start2))
def main():
    print("\nPHASE 21 - AUTOMATIC SPEAKER VOICE ALIGNMENT")
    print("=" * 55)
    transcript = json.loads(TRANSCRIPT_FILE.read_text(encoding="utf-8"))
    diarization = json.loads(DIARIZATION_FILE.read_text(encoding="utf-8"))
    voice_analysis = analyze_speakers(AUDIO_FILE, DIARIZATION_FILE)
    voice_mapping = {
        speaker: details["assigned_voice"]
        for speaker, details in voice_analysis.items()
    }
    speaker_intervals = diarization["segments"]
    aligned_segments = []
    for index, segment in enumerate(transcript["segments"], 1):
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
        if overlap_by_speaker:
            best_speaker = max(
                overlap_by_speaker,
                key=overlap_by_speaker.get
            )
            best_overlap = overlap_by_speaker[best_speaker]
            if best_overlap >= 0.15:
                assigned_speaker = best_speaker
            else:
                assigned_speaker = "UNKNOWN"
                best_overlap = 0.0
        else:
            assigned_speaker = "UNKNOWN"
            best_overlap = 0.0
        voice = voice_mapping.get(assigned_speaker, "default_voice")
        aligned_segments.append({
            "segment_id": index,
            "start": start,
            "end": end,
            "text": segment["text"],
            "speaker": assigned_speaker,
            "voice": voice,
            "overlap_seconds": round(best_overlap, 3)
        })
    result = {
        "total_transcript_segments": len(aligned_segments),
        "total_detected_speakers": diarization["speaker_count"],
        "voice_mapping": voice_mapping,
        "voice_analysis": voice_analysis,
        "segments": aligned_segments
    }
    OUTPUT_FILE.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT_FILE.write_text(
        json.dumps(result, ensure_ascii=False, indent=4),
        encoding="utf-8"
    )
    print("\nAUTOMATIC VOICE MAPPING")
    for speaker, voice in voice_mapping.items():
        print(f"{speaker}: {voice}")
    print("\nALIGNMENT COMPLETED")
    print("Transcript segments:", len(aligned_segments))
    print("Saved:", OUTPUT_FILE)
if __name__ == "__main__":
    main()
