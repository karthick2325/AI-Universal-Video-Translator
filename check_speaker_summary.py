
import json
from collections import Counter

with open(
    "speaker_data/speaker_labeled_words.json",
    encoding="utf-8"
) as f:
    words = json.load(f)

counts = Counter()
durations = Counter()

for item in words:
    speaker = item["speaker"]
    counts[speaker] += 1

    duration = max(
        0,
        item["end"] - item["start"]
    )
    durations[speaker] += duration

print("\nFULL VIDEO SPEAKER SUMMARY")
print("-" * 40)

for speaker in counts:
    print(
        f"{speaker}: "
        f"{counts[speaker]} words | "
        f"{durations[speaker]:.2f} seconds"
    )

print("\nUNKNOWN WORDS:", counts["UNKNOWN"])
