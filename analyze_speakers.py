import json
import numpy as np
import soundfile as sf
from scipy.signal import find_peaks

audio_path = r"extracted_audio\06498d5a2db442b999cebe493cd02c88.wav"

with open("speaker_data/speaker_segments.json", encoding="utf-8") as f:
    speakers = json.load(f)

audio, sr = sf.read(audio_path)

if audio.ndim > 1:
    audio = np.mean(audio, axis=1)

def estimate_pitch(signal, sr):
    frame_size = int(sr * 0.04)
    hop_size = int(sr * 0.02)
    pitches = []

    for start in range(0, len(signal) - frame_size, hop_size):
        frame = signal[start:start + frame_size]
        frame = frame - np.mean(frame)

        if np.sqrt(np.mean(frame ** 2)) < 0.01:
            continue

        correlation = np.correlate(
            frame, frame, mode="full"
        )

        correlation = correlation[len(correlation) // 2:]

        min_lag = int(sr / 400)
        max_lag = min(int(sr / 70), len(correlation))

        if max_lag <= min_lag:
            continue

        search_area = correlation[min_lag:max_lag]

        peaks, _ = find_peaks(search_area)

        if len(peaks) == 0:
            continue

        best_peak = peaks[
            np.argmax(search_area[peaks])
        ]

        lag = best_peak + min_lag

        if lag > 0:
            pitch = sr / lag

            if 70 <= pitch <= 400:
                pitches.append(pitch)

    return pitches

print("\nPITCH ANALYSIS")
print("-" * 40)

for speaker_id in sorted(set(s["speaker"] for s in speakers)):

    segments = [s for s in speakers if s["speaker"] == speaker_id]

    if sum(s["end"] - s["start"] for s in segments) < 2:
        print(f"{speaker_id}: Insufficient audio")
        continue

    pitch_values = []

    for segment in segments:
        start = int(segment["start"] * sr)
        end = int(segment["end"] * sr)

        values = estimate_pitch(audio[start:end], sr)
        pitch_values.extend(values)

    if pitch_values:
        print(f"\n{speaker_id}")
        print(f"Average pitch: {np.median(pitch_values):.1f} Hz")
        print(f"Pitch samples: {len(pitch_values)}")
    else:
        print(f"{speaker_id}: Pitch unavailable")