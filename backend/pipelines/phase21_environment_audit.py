import sys
import hashlib
from pathlib import Path
print("PHASE 21 - ENVIRONMENT AUDIT")
print("=" * 55)
venv = Path(".venv_diarization")
print("Diarization environment exists:", venv.exists())
video = Path("output_videos/translated_tamil_pipeline_v2.mp4")
print("Working V2 video exists:", video.exists())
if video.exists():
    digest = hashlib.sha256(video.read_bytes()).hexdigest()
    print("V2 video SHA256:", digest)
print("\nChecking diarization environment...")
python = venv / "Scripts" / "python.exe"
if python.exists():
    import subprocess
    result = subprocess.run(
        [
            str(python), "-c",
            "import torch, pyannote.audio; "
            "print('PyTorch:', torch.__version__); "
            "print('Pyannote:', pyannote.audio.__version__ if hasattr(pyannote.audio, '__version__') else 'Available'); "
            "print('CUDA:', torch.cuda.is_available())"
        ],
        capture_output=True,
        text=True
    )
    print(result.stdout)
    if result.stderr:
        print("ERROR:", result.stderr[-1500:])
else:
    print("Diarization Python executable not found.")
print("=" * 55)
