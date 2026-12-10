
import json
import os

with open("transcripts/transcript.json", encoding="utf-8") as f:
    transcript = json.load(f)

with open("speaker_data/speaker_segments.json", encoding="utf-8") as f:
    speakers = json.load(f)

mapped_segments = []

for segment in transcript["segments"]:

    start = segment["start"]
    end = segment["end"]

    overlap_data = {}

    for speaker in speakers:

        overlap_start = max(start, speaker["start"])
        overlap_end = min(end, speaker["end"])

        overlap = max(0, overlap_end - overlap_start)

        if overlap > 0:
            name = speaker["speaker"]
            overlap_data[name] = (
                overlap_data.get(name, 0) + overlap
            )

    if overlap_data:
        primary = max(overlap_data, key=overlap_data.get)
        all_speakers = list(overlap_data.keys())
    else:
        primary = "UNKNOWN"
        all_speakers = []

    mapped_segments.append({
        "start": start,
        "end": end,
        "text": segment["text"],
        "primary_speaker": primary,
        "speakers_present": all_speakers,
        "overlap_seconds": {
            name: round(duration, 2)
            for name, duration in overlap_data.items()
        },
        "speaker_type": (
            "MIXED" if len(all_speakers) > 1
            else "SINGLE"
        )
    })

os.makedirs("speaker_data", exist_ok=True)

with open(
    "speaker_data/mapped_transcript.json",
    "w",
    encoding="utf-8"
) as f:
    json.dump(mapped_segments, f, indent=4, ensure_ascii=False)

print("IMPROVED SPEAKER MAPPING COMPLETED!")
print("Total segments:", len(mapped_segments))

for item in mapped_segments:
    if item["speaker_type"] == "MIXED":
        print("\nMIXED SPEAKER:", item)
