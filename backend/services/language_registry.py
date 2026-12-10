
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
        "female_voice": {
            "model": TTS_MODEL_DIR / "tamil" / "ta_IN-rasa_female-medium.onnx",
            "config": TTS_MODEL_DIR / "tamil" / "ta_IN-rasa_female-medium.onnx.json",
            "repo_id": "tinisoft/piper-ta_IN-rasa_female-medium",
            "model_filename": "ta_IN-rasa_female-medium.onnx",
            "config_filename": "ta_IN-rasa_female-medium.onnx.json",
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
    from huggingface_hub import hf_hub_download

    voices = VOICE_REGISTRY.get(language, {})
    available_voices = {}

    for voice_name, details in voices.items():
        model_path = details["model"]
        config_path = details["config"]

        # First, check whether the model already exists locally
        if model_path.is_file() and config_path.is_file():
            available_voices[voice_name] = {
                **details,
                "model": model_path,
                "config": config_path,
            }
            continue

        # Download missing models from Hugging Face
        repo_id = details.get("repo_id")

        if repo_id:
            try:
                model_path.parent.mkdir(parents=True, exist_ok=True)

                downloaded_model = hf_hub_download(
                    repo_id=repo_id,
                    filename=details["model_filename"],
                    local_dir=str(model_path.parent),
                )

                downloaded_config = hf_hub_download(
                    repo_id=repo_id,
                    filename=details["config_filename"],
                    local_dir=str(config_path.parent),
                )

                downloaded_model = Path(downloaded_model)
                downloaded_config = Path(downloaded_config)

                if downloaded_model.is_file() and downloaded_config.is_file():
                    available_voices[voice_name] = {
                        **details,
                        "model": downloaded_model,
                        "config": downloaded_config,
                    }

            except Exception as error:
                print(
                    f"Voice download failed for {language} - "
                    f"{voice_name}: {error}"
                )

    return available_voices


def is_tts_available(language):
    return bool(get_available_voices(language))
