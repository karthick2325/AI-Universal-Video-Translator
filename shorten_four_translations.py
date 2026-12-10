import json
from pathlib import Path

base = Path(__file__).resolve().parent

source = base / "translated_text" / "translated_segments.json"
output = base / "translated_text" / "translated_segments_shortened.json"

with open(source, "r", encoding="utf-8") as f:
    data = json.load(f)

corrections = {
    13: "விரும்பினால் வீடியோவை மீண்டும் பார்த்து, கேட்டுக்கொண்டே வினாடி வினாவுக்குப் பதிலளிக்கலாம். பிறகு பதில்களைச் சரிபார்க்கலாம்.",
    22: "வினாடி வினா வேண்டாம்; மக்கள் பதிலளித்ததை ரசித்துக் கேட்டாலே போதும்.",
    27: "பல ஆண்டுகள் ஆசிரியராக இருந்ததால், இந்தப் பயிற்சிகளை நானே உருவாக்கினேன். அவற்றை மிகவும் பரிந்துரைக்கிறேன்.",
    30: "அவை வேடிக்கையும் சுவாரஸ்யமும் நிறைந்தவை."
}

for number, tamil_text in corrections.items():
    data["segments"][number - 1]["translated_text"] = tamil_text

with open(output, "w", encoding="utf-8") as f:
    json.dump(data, f, ensure_ascii=False, indent=4)

print("TRANSLATIONS UPDATED SUCCESSFULLY!")
print("Updated segments:", list(corrections.keys()))
print("New file:", output)