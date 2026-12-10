from pathlib import Path
from piper import PiperVoice, SynthesisConfig
import wave
from backend.services.language_registry import get_available_voices
_loaded_voices = {}
def load_voice(language, voice_name):
    available_voices = get_available_voices(language)
    if voice_name not in available_voices:
        raise ValueError(
            f"Voice '{voice_name}' is not available for {language}"
        )
    model_path = available_voices[voice_name]["model"]
    cache_key = (language, voice_name)
    if cache_key not in _loaded_voices:
        _loaded_voices[cache_key] = PiperVoice.load(str(model_path))
    return _loaded_voices[cache_key]
def generate_audio(text, language, voice_name, output_path):
    if not text or not text.strip():
        raise ValueError("Text cannot be empty")
    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    available_voices = get_available_voices(language)
    if voice_name not in available_voices:
        raise ValueError(
            f"Voice '{voice_name}' is not available for {language}"
        )
    voice_details = available_voices[voice_name]
    speaker_id = voice_details.get("speaker_id")
    voice = load_voice(language, voice_name)
    with wave.open(str(output_path), "wb") as wav_file:
        if speaker_id is not None:
            voice.synthesize_wav(
                text.strip(),
                wav_file,
                syn_config=SynthesisConfig(speaker_id=speaker_id)
            )
        else:
            voice.synthesize_wav(text.strip(), wav_file)
    return output_path
