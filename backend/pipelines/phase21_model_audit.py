import os
from pathlib import Path
print("PYANNOTE MODEL CACHE AUDIT")
print("=" * 55)
print("HF_TOKEN configured:", bool(os.getenv("HF_TOKEN")))
print("HUGGINGFACE_HUB_TOKEN configured:", bool(os.getenv("HUGGINGFACE_HUB_TOKEN")))
try:
    from huggingface_hub import scan_cache_dir
    cache = scan_cache_dir()
    found = False
    for repo in cache.repos:
        if "pyannote" in repo.repo_id.lower():
            found = True
            print("\nCached model:", repo.repo_id)
            print("Local path:", repo.repo_path)
    if not found:
        print("\nNo cached Pyannote models found.")
except Exception as e:
    print("Cache audit error:", str(e))
print("\nHF_HOME:", os.getenv("HF_HOME", "Default Hugging Face cache"))
print("=" * 55)
