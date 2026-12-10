import json
import wave
from pathlib import Path
import numpy as np
import parselmouth
def analyze_speakers(audio_path, diarization_path):
    audio_path = Path(audio_path)
    diarization_path = Path(diarization_path)
    with wave.open(str(audio_path), "rb") as wav:
        sample_rate = wav.getframerate()
        channels = wav.getnchannels()
        sample_width = wav.getsampwidth()
        if sample_width != 2:
            raise ValueError("Expected 16-bit PCM WAV audio")
        audio = np.frombuffer(
            wav.readframes(wav.getnframes()),
            dtype=np.int16
        )
        if channels > 1:
            audio = audio.reshape(-1, channels).mean(axis=1)
        audio = audio.astype(np.float64) / 32768.0
    diarization = json.loads(
        diarization_path.read_text(encoding="utf-8")
    )
    results = {}
    for speaker in diarization["speakers"]:
        pitch_values = []
        total_duration = 0.0
        for segment in diarization["segments"]:
            if segment["speaker"] != speaker:
                continue
            start = max(0, int(float(segment["start"]) * sample_rate))
            end = min(len(audio), int(float(segment["end"]) * sample_rate))
            if end - start < int(0.5 * sample_rate):
                continue
            chunk = audio[start:end]
            total_duration += len(chunk) / sample_rate
            sound = parselmouth.Sound(
                chunk,
                sampling_frequency=sample_rate
            )
            pitch = sound.to_pitch_ac(
                time_step=0.02,
                pitch_floor=65,
                pitch_ceiling=400
            )
            values = pitch.selected_array["frequency"]
            voiced = values[values > 0]
            pitch_values.extend(voiced.tolist())
        voiced_frames = len(pitch_values)
        result = {
            "speaker": speaker,
            "audio_duration_seconds": round(total_duration, 2),
            "voiced_frames": voiced_frames,
            "median_pitch_hz": None,
            "voice_profile": "unknown",
            "assigned_voice": "default_voice",
            "confidence": "low"
        }
        if total_duration >= 1.0 and voiced_frames >= 100:
            median_pitch = float(np.median(pitch_values))
            result["median_pitch_hz"] = round(median_pitch, 2)
            if median_pitch < 140:
                result["voice_profile"] = "male_sounding"
                result["assigned_voice"] = "male_voice"
                result["confidence"] = "provisional"
            elif median_pitch > 180:
                result["voice_profile"] = "female_sounding"
                result["assigned_voice"] = "female_voice"
                result["confidence"] = "provisional"
        results[speaker] = result
    return results
if __name__ == "__main__":
    base_dir = Path(__file__).resolve().parents[2]
    audio = base_dir / "extracted_audio" / "phase21_diarization_source.wav"
    diarization = (
        base_dir / "transcripts" / "phase21_speaker_diarization"
        / "speaker_segments.json"
    )
    results = analyze_speakers(audio, diarization)
    print("\nAUTOMATIC SPEAKER VOICE ANALYSIS")
    print("=" * 50)
    for speaker, result in results.items():
        print(json.dumps(result, indent=2))
    print("\nANALYSIS COMPLETED")
