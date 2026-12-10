import json
from pathlib import Path
job_id = "c37f58287899489ea06c9a30f1ccd20f"
source = Path("translated_text") / f"{job_id}_translated.json"
output = Path("translated_text") / f"{job_id}_translated_optimized.json"
with open(source, "r", encoding="utf-8") as file:
    segments = json.load(file)
optimized = {
    1: "அனைவருக்கும் வணக்கம்! நான் டாட், LO ஆசிரியரும் உருவாக்கியவரும். இந்தப் பாடத்தில் பார்க்கப்போவது...",
    6: "மாணவர்கள் வீடியோவைப் பார்த்து, விரும்பினால் உரையைப் படித்து வினாடி வினாவும் செய்யலாம்.",
    13: "விரும்பினால் வீடியோவை மீண்டும் இயக்கலாம். கேட்கும்போதே வினாடி வினா செய்யலாம். அல்லது முதலில் பதிலளித்து, பிறகு வீடியோவைப் பார்த்துச் சரிபார்க்கலாம்.",
    22: "வினாடி வினா தேவையில்லை. மக்களின் பதில்களை ரசித்துக் கேட்கலாம்.",
    27: "அவற்றை மிகவும் பரிந்துரைக்கிறேன். பல ஆண்டுகள் ஆசிரியராக இருந்தபின் இந்தச் செயல்பாடுகளை நானே வடிவமைத்தேன்.",
    30: "அவை வேடிக்கையாகவும் சுவாரஸ்யமாகவும் இருக்கும்."
}
updated = 0
for item in segments:
    segment_id = item["segment_id"]
    if segment_id in optimized:
        item["translated_text"] = optimized[segment_id]
        updated += 1
with open(output, "w", encoding="utf-8") as file:
    json.dump(segments, file, ensure_ascii=False, indent=4)
print("OPTIMIZATION COMPLETED")
print("Total segments:", len(segments))
print("Updated segments:", updated)
print("Original file preserved:", source)
print("New file:", output)
