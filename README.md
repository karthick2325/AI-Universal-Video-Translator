# 🌍 AI Universal Video Translator

An AI-powered multilingual video translation and dubbing application built using Python and Streamlit. Upload a video, select your target language, and generate a translated video with AI-generated speech.

## 🚀 Project Overview

AI Universal Video Translator converts spoken content in videos into another language while preserving the original video.

The system combines speech recognition, AI translation, speaker diarization, voice analysis, text-to-speech generation, and audio-video synchronization.

## ✨ Key Features

- **Video Upload:** Upload videos for translation.
- **Speech Recognition:** Extract speech and generate transcripts using Faster-Whisper.
- **Automatic Language Detection:** Identify the original spoken language.
- **AI Translation:** Translate speech using Gemini.
- **Speaker Detection:** Identify multiple speakers using Pyannote.
- **Voice Analysis:** Analyze speaker voice characteristics.
- **Gender-based Voice Selection:** Approximate male-sounding and female-sounding voices.
- **AI Text-to-Speech:** Generate translated speech using Piper TTS.
- **Audio Synchronization:** Synchronize generated speech with the original video timeline.
- **Subtitle Generation:** Generate subtitles for translated speech.
- **Video Export:** Merge translated audio with the original video.
- **Download:** Download the final translated video.

## 🛠️ Technology Stack

| Category | Technologies |
|---|---|
| Programming Language | Python |
| Frontend | Streamlit |
| Speech Recognition | Faster-Whisper |
| Translation | Google Gemini |
| Speaker Diarization | Pyannote Audio |
| Voice Analysis | Parselmouth |
| Text-to-Speech | Piper TTS |
| Audio / Video Processing | FFmpeg |
| Version Control | Git & GitHub |

## 📂 Project Structure

```text
AI-Universal-Video-Translator/
│
├── app.py
├── config.py
├── requirements.txt
├── README.md
│
├── backend/
│   ├── pipelines/
│   ├── services/
│   └── utils/
│
├── ai_models/
│   ├── speech_recognition/
│   ├── translation/
│   └── text_to_speech/
│
├── frontend/
├── uploads/
├── extracted_audio/
├── transcripts/
├── translated_text/
├── translated_audio/
├── subtitles/
└── output_videos/
```

## ⚙️ Installation and Setup

### 1. Clone the Repository

```bash
git clone https://github.com/karthick2325/AI-Universal-Video-Translator.git
```

### 2. Open the Project Folder

```bash
cd AI-Universal-Video-Translator
```

### 3. Create a Virtual Environment

```bash
python -m venv .venv
```

### 4. Activate the Environment (Windows)

```powershell
.venv\Scripts\activate
```

### 5. Install Dependencies

```bash
pip install -r requirements.txt
```

### 6. Configure API Credentials

Configure your Gemini API key using the environment variable or secrets configuration expected by the application.

Never upload API keys or `.env` files to GitHub.

### 7. Install FFmpeg

Install FFmpeg and ensure that it is available in your system PATH.

### 8. Run the Application

```bash
streamlit run app.py
```

## 🔄 Application Workflow

1. Upload a video.
2. Select the target language.
3. Extract audio from the video.
4. Transcribe the original speech.
5. Detect the source language.
6. Translate the transcript.
7. Identify speakers and analyze their voices.
8. Generate translated speech using available voices.
9. Synchronize the generated audio.
10. Merge translated audio with the original video.
11. Download the final translated video.

## 🔐 Requirements

- Python 3.12
- FFmpeg
- Gemini API credentials
- Compatible speech recognition and diarization models
- Piper voice models for the selected target language
- Sufficient RAM and storage for AI model processing

## ⚠️ Important Notes

- AI model weights and voice models are not included in this GitHub repository.
- Required models must be downloaded and configured separately.
- Gemini translation requires an internet connection and API access.
- Speaker voice classification is approximate and based on acoustic characteristics.
- Available target languages depend on the installed voice models.
- Cloud deployment may require additional memory and storage resources.

## 👨‍💻 Developer

**Karthick V**

AI Universal Video Translator

GitHub: https://github.com/karthick2325

## 📌 Project Status

Development and integration in progress.

---

**AI Universal Video Translator – Breaking Language Barriers Through AI.**
