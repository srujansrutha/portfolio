"""Upload the quantized GGUF to Hugging Face so the VM can download it.

  hf auth login                                  (once; your token stays on this PC)
  python upload_hf.py your-user/portfolio-comms  [--private]
"""
import sys

from huggingface_hub import HfApi

from common import OUT

args = [a for a in sys.argv[1:] if not a.startswith("--")]
if not args:
    sys.exit("usage: python upload_hf.py <hf-user/repo-name> [--private]")
repo, private = args[0], "--private" in sys.argv
gguf = OUT / "portfolio-q4_k_m.gguf"
if not gguf.exists():
    sys.exit("Run convert_gguf.ps1 first - out/portfolio-q4_k_m.gguf is missing.")
api = HfApi()
api.create_repo(repo, repo_type="model", private=private, exist_ok=True)
api.upload_file(path_or_fileobj=str(gguf), path_in_repo=gguf.name, repo_id=repo, repo_type="model")
print("Uploaded:", f"https://huggingface.co/{repo}/blob/main/{gguf.name}")