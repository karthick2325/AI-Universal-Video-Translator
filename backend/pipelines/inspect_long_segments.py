import json
from pathlib import Path
p = Path(r"translated_text\c37f58287899489ea06c9a30f1ccd20f_translated.json")
data = json.load(open(p, encoding="utf-8"))
for item in data:
    if item["segment_id"] in [1, 6, 13, 22, 27, 30]:
        print("\nSEGMENT:", item["segment_id"])
        print("TIME:", item["start"], "-", item["end"])
        print("ENGLISH:", item["original_text"])
        print("TAMIL:", item["translated_text"])
        print("-" * 60)
