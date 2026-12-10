import json
from pathlib import Path
job_id = "c37f58287899489ea06c9a30f1ccd20f"
path = Path("translated_text") / f"{job_id}_translated_optimized.json"
with open(path, "r", encoding="utf-8") as file:
    data = json.load(file)
for item in data:
    if item["segment_id"] == 30:
        item["translated_text"] = "அவை வேடிக்கையும் சுவாரஸ்யமும் நிறைந்தவை."
        print("Segment 030 updated:")
        print(item["translated_text"])
with open(path, "w", encoding="utf-8") as file:
    json.dump(data, file, ensure_ascii=False, indent=4)
print("Translation saved successfully.")
