
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parents[2]

LANGUAGES = {
    "English": "eng_Latn",
    "Tamil": "tam_Taml",
    "Hindi": "hin_Deva",
    "Telugu": "tel_Telu",
    "Malayalam": "mal_Mlym",
    "Kannada": "kan_Knda",
    "French": "fra_Latn",
    "Spanish": "spa_Latn",
    "German": "deu_Latn",
    "Japanese": "jpn_Jpan",
    "Chinese": "zho_Hans",
    "Arabic": "arb_Arab",
    "Italian": "ita_Latn",
    "Portuguese": "por_Latn",
}

TTS_MODEL_DIR = BASE_DIR / "ai_models" / "text_to_speech"

VOICE_REGISTRY = {
    "English": {
        "default_voice": {
            "model": TTS_MODEL_DIR / "english" / "en" / "en_US" / "lessac" / "medium" / "en_US-lessac-medium.onnx",
            "config": TTS_MODEL_DIR / "english" / "en" / "en_US" / "lessac" / "medium" / "en_US-lessac-medium.onnx.json",
        },
    },
    "Spanish": {
        "male_voice": {
            "model": TTS_MODEL_DIR / "spanish" / "es" / "es_ES" / "sharvard" / "medium" / "es_ES-sharvard-medium.onnx",
            "config": TTS_MODEL_DIR / "spanish" / "es" / "es_ES" / "sharvard" / "medium" / "es_ES-sharvard-medium.onnx.json",
            "speaker_id": 0,
        },
        "female_voice": {
            "model": TTS_MODEL_DIR / "spanish" / "es" / "es_ES" / "sharvard" / "medium" / "es_ES-sharvard-medium.onnx",
            "config": TTS_MODEL_DIR / "spanish" / "es" / "es_ES" / "sharvard" / "medium" / "es_ES-sharvard-medium.onnx.json",
            "speaker_id": 1,
        },
    },
    "German": {
        "default_voice": {
            "model": TTS_MODEL_DIR / "german" / "de" / "de_DE" / "kerstin" / "medium" / "de_DE-kerstin-medium.onnx",
            "config": TTS_MODEL_DIR / "german" / "de" / "de_DE" / "kerstin" / "medium" / "de_DE-kerstin-medium.onnx.json",
        },
    },
    "Italian": {
        "default_voice": {
            "model": TTS_MODEL_DIR / "italian" / "it" / "it_IT" / "paola" / "medium" / "it_IT-paola-medium.onnx",
            "config": TTS_MODEL_DIR / "italian" / "it" / "it_IT" / "paola" / "medium" / "it_IT-paola-medium.onnx.json",
        },
    },
    "Portuguese": {
        "default_voice": {
            "model": TTS_MODEL_DIR / "portuguese" / "pt" / "pt_BR" / "faber" / "medium" / "pt_BR-faber-medium.onnx",
            "config": TTS_MODEL_DIR / "portuguese" / "pt" / "pt_BR" / "faber" / "medium" / "pt_BR-faber-medium.onnx.json",
        },
    },
    "Tamil": {
        "male_voice": {
            "model": TTS_MODEL_DIR / "tamil" / "ta_IN-rasa_male-medium.onnx",
            "config": TTS_MODEL_DIR / "tamil" / "ta_IN-rasa_male-medium.onnx.json",
        },
        "female_voice": {
            "model": TTS_MODEL_DIR / "tamil" / "ta_IN-rasa_female-medium.onnx",
            "config": TTS_MODEL_DIR / "tamil" / "ta_IN-rasa_female-medium.onnx.json",
        },
    },
    "Hindi": {
        "male_voice": {
            "model": TTS_MODEL_DIR / "hindi" / "hi_IN-pratham-medium.onnx",
            "config": TTS_MODEL_DIR / "hindi" / "hi_IN-pratham-medium.onnx.json",
        },
    },
    "Telugu": {
        "female_voice": {
            "model": TTS_MODEL_DIR / "telugu" / "te_IN-maya-medium.onnx",
            "config": TTS_MODEL_DIR / "telugu" / "te_IN-maya-medium.onnx.json",
        },
    },
    "French": {
        "female_voice": {
            "model": TTS_MODEL_DIR / "french" / "fr" / "fr_FR" / "upmc" / "medium" / "fr_FR-upmc-medium.onnx",
            "config": TTS_MODEL_DIR / "french" / "fr" / "fr_FR" / "upmc" / "medium" / "fr_FR-upmc-medium.onnx.json",
            "speaker_id": 0,
        },
        "male_voice": {
            "model": TTS_MODEL_DIR / "french" / "fr" / "fr_FR" / "upmc" / "medium" / "fr_FR-upmc-medium.onnx",
            "config": TTS_MODEL_DIR / "french" / "fr" / "fr_FR" / "upmc" / "medium" / "fr_FR-upmc-medium.onnx.json",
            "speaker_id": 1,
        },
    },
    "Malayalam": {
        "male_voice": {
            "model": TTS_MODEL_DIR / "malayalam" / "ml_IN-arjun-medium.onnx",
            "config": TTS_MODEL_DIR / "malayalam" / "ml_IN-arjun-medium.onnx.json",
        },
    },
}


def get_supported_languages():
    return list(LANGUAGES.keys())


def get_translation_code(language):
    if language not in LANGUAGES:
        raise ValueError(f"Unsupported translation language: {language}")
    return LANGUAGES[language]


def get_available_voices(language):
    voices = VOICE_REGISTRY.get(language, {})

    return {
        voice_name: details
        for voice_name, details in voices.items()
        if details["model"].is_file()
        and details["config"].is_file()
    }


def is_tts_available(language):
    return bool(get_available_voices(language))


