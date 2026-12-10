import os
from pathlib import Path
from huggingface_hub import scan_cache_dir
os.environ["HF_HUB_OFFLINE"] = "1"
os.environ["TRANSFORMERS_OFFLINE"] = "1"
print("LOCAL PYANNOTE MODEL LOADING")
print("=" * 55)
cache = scan_cache_dir()
repo = next(
    (r for r in cache.repos
     if r.repo_id == "pyannote/speaker-diarization-community-1"),
    None
)
if repo is None:
    raise RuntimeError("Cached model not found")
revision = list(repo.revisions)[0]
model_path = Path(revision.snapshot_path)
print("Snapshot:", model_path)
print("Loading model in offline mode...")
from pyannote.audio import Pipeline
pipeline = Pipeline.from_pretrained(str(model_path))
if pipeline is None:
    raise RuntimeError("Pipeline loading failed")
print("\nSUCCESS: Local Pyannote model loaded!")
print("Pipeline:", type(pipeline).__name__)
print("Offline mode: Enabled")
print("=" * 55)
