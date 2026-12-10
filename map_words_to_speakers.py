
import json
import os

# Load word timestamps
with open(
    "transcripts/word_timestamps.json",
    encoding="utf-8"
) as f:
    words = json.load(f)

# Load corrected speaker timestamps
with open(
    "speaker_data/corrected_speaker_segments.json",
    encoding="utf-8"
) as f:
    speakers = json.load(f)

mapped_words = []

for word in words:

    start = float(word["start"])
    end = float(word["end"])

    # Fix zero-duration word timestamps
    if end <= start:
        end = start + 0.10

    overlap_data = {}

    for speaker in speakers:

        overlap = max(
            0,
            min(end, speaker["end"])
            - max(start, speaker["start"])
        )

        if overlap > 0:
            name = speaker["speaker"]
            overlap_data[name] = (
                overlap_data.get(name, 0) + overlap
            )

    if overlap_data:
        assigned_speaker = max(
            overlap_data,
            key=overlap_data.get
        )
    else:
        assigned_speaker = "UNKNOWN"

    mapped_words.append({
        "start": start,
        "end": end,
        "word": word["word"],
        "speaker": assigned_speaker
    })

os.makedirs("speaker_data", exist_ok=True)

output_path = "speaker_data/speaker_labeled_words.json"

with open(output_path, "w", encoding="utf-8") as f:
    json.dump(
        mapped_words,
        f,
        indent=4,
        ensure_ascii=False
    )

print("WORD-LEVEL SPEAKER MAPPING COMPLETED!")
print("Total words:", len(mapped_words))
print("Saved:", output_path)

print("\nSPEAKER MAPPING: 205–213 SECONDS")

for item in mapped_words:
    if 205 <= item["start"] <= 213:
        print(
            f'{item["start"]:.2f} - '
            f'{item["end"]:.2f} | '
            f'{item["speaker"]} | '
            f'{item["word"]}'
        )
