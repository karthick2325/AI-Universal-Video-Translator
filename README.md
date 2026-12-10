# 🌍 AI Universal Video Translator

**Breaking Language Barriers Through AI-Powered Video Translation and Dubbing**

An AI-powered multilingual video translation and dubbing application built using Python and Streamlit. It converts spoken content in videos into a selected target language while preserving the original video.

<p align="center">

**🚀 Live Application:**  
https://ai-universal-video-translator.streamlit.app/

**💻 GitHub Repository:**  
https://github.com/karthick2325/AI-Universal-Video-Translator

</p>

---

## 🚀 Project Overview

AI Universal Video Translator makes video content accessible across different languages.

The application combines Automatic Speech Recognition (ASR), AI-powered translation, speaker diarization, voice characteristic analysis, multilingual Text-to-Speech (TTS), and audio-video synchronization to generate translated videos.

Users can upload a video, select a supported target language, and generate a dubbed video using AI-generated speech.

## 🖥️ Application Preview

<img width="1364" height="681" alt="OUTPUT" src="https://github.com/user-attachments/assets/1bea2836-b2cd-4dcf-b767-49fcb5157a53" />


## ✨ Key Features

- **Video Upload:** Upload video files for translation.
- **Automatic Speech Recognition:** Generate transcripts using Faster-Whisper.
- **Language Detection:** Identify the original spoken language.
- **AI-Powered Translation:** Translate speech using Google Gemini.
- **Speaker Diarization:** Identify multiple speakers using Pyannote Audio.
- **Voice Analysis:** Analyze speaker voice characteristics.
- **Voice Selection:** Select approximate male-sounding or female-sounding voices.
- **Multilingual Text-to-Speech:** Generate translated speech using Piper TTS.
- **Audio Synchronization:** Align generated speech with the video timeline.
- **Subtitle Generation:** Generate translated subtitles.
- **Video Processing:** Combine translated audio with the original video using FFmpeg.
- **Video Download:** Download the final translated video.

## 🛠️ Technology Stack

| Category | Technologies |
|---|---|
| Programming Language | Python 3.12 |
| Frontend | Streamlit |
| Speech Recognition | Faster-Whisper |
| AI Translation | Google Gemini |
| Speaker Diarization | Pyannote Audio |
| Voice Analysis | Parselmouth |
| Text-to-Speech | Piper TTS |
| Audio Processing | Wave, NumPy |
| Video Processing | FFmpeg |
| Version Control | Git, GitHub |

## 🏗️ Project Architecture

```text
AI-Universal-Video-Translator/
│
├── app.py
├── config.py
├── requirements.txt
├── README.md
│
├── frontend/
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
├── uploads/
├── extracted_audio/
├── transcripts/
├── translated_text/
├── translated_audio/
├── subtitles/
├── output_videos/
│
└── archive/
    └── development_scripts/
```

## 🔄 Application Workflow

1. Upload a video.
2. Select the target language.
3. Extract audio using FFmpeg.
4. Convert speech into text using Faster-Whisper.
5. Detect the original language.
6. Translate the transcript using Google Gemini.
7. Identify speakers using Pyannote Audio.
8. Analyze voice characteristics using Parselmouth.
9. Generate translated speech using Piper TTS.
10. Synchronize the generated audio with the video timeline.
11. Generate translated subtitles.
12. Combine translated audio with the original video.
13. Download the final translated video.

## ⚙️ Installation and Setup

### 1. Clone the Repository

```bash
git clone https://github.com/karthick2325/AI-Universal-Video-Translator.git
```

### 2. Navigate to the Project Folder

```bash
cd AI-Universal-Video-Translator
```

### 3. Create a Virtual Environment

```bash
python -m venv .venv
```

### 4. Activate the Virtual Environment (Windows)

```powershell
.venv\Scripts\activate
```

### 5. Install Dependencies

```bash
pip install -r requirements.txt
```

### 6. Configure API Credentials

Configure your Gemini API key using the environment variable or Streamlit secrets configuration expected by the application.

Never upload API keys or `.env` files to GitHub.

### 7. Install FFmpeg

Install FFmpeg and configure it in your system PATH.

### 8. Run the Application

```bash
streamlit run app.py
```

## 🔐 System Requirements

- Python 3.12
- FFmpeg
- Gemini API credentials
- Compatible speech recognition models
- Compatible speaker diarization models
- Piper voice models for supported target languages
- Sufficient RAM and disk storage for AI model processing

## ⚠️ Important Notes

- AI model weights and voice models are not included in this repository.
- Required models must be downloaded and configured separately.
- Gemini translation requires internet connectivity and API access.
- Speaker voice classification is approximate and based on acoustic characteristics.
- Available target languages depend on installed voice models.
- Cloud deployment may require additional memory, processing capacity, and storage.

## 👨‍💻 Developer

**Karthick V**

AI Universal Video Translator

- **GitHub Profile:** https://github.com/karthick2325
- **Live Application:** https://ai-universal-video-translator.streamlit.app/

## 📌 Project Status

**Development and Integration in Progress**

The application is under active development, with ongoing improvements to multilingual support, speaker-aware dubbing, synchronization, and deployment.

---

<p align="center">

**🌍 AI Universal Video Translator**

*Breaking Language Barriers Through AI.*

</p>
