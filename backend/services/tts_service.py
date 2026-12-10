
from pathlib import Path
from piper import PiperVoice
import wave

BASE_DIR = Path(__file__).resolve().parents[2]

TAMIL_MODEL_DIR = (
    BASE_DIR / "ai_models" / "text_to_speech" / "tamil"
)

VOICE_MODELS = {
    "male_voice": TAMIL_MODEL_DIR / "ta_IN-rasa_male-medium.onnx",
    "female_voice": TAMIL_MODEL_DIR / "ta_IN-rasa_female-medium.onnx",
}

_loaded_voices = {}


def get_voice(voice_name):
    if voice_name not in VOICE_MODELS:
        raise ValueError(f"Unsupported voice: {voice_name}")

    if voice_name not in _loaded_voices:
        model_path = VOICE_MODELS[voice_name]

        if not model_path.exists():
            raise FileNotFoundError(model_path)

        _loaded_voices[voice_name] = PiperVoice.load(
            str(model_path)
        )

    return _loaded_voices[voice_name]


def generate_tamil_audio(text, voice_name, output_path):
    if not text or not text.strip():
        raise ValueError("Text cannot be empty")

    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)

    voice = get_voice(voice_name)

    with wave.open(str(output_path), "wb") as wav_file:
        voice.synthesize_wav(text.strip(), wav_file)

    return output_path
