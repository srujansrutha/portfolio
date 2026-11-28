# COMMS small model

Fine-tunes a tiny chat model (default `Qwen/Qwen2.5-0.5B-Instruct`) on this portfolio's own data, shrinks it
to about 400 MB (GGUF, Q4_K_M) and serves it on the Azure VM with llama.cpp. Weights are git-ignored
(`out/`, `tools/`, `data/`, `*.gguf`); the model itself lives on Hugging Face.

## On this PC (run inside `model\`, in this order)

| Step | Command | Result |
|---|---|---|
| 0 | `.\setup_env.ps1` (once) | `.venv` with PyTorch (CUDA 12.8) and training libraries |
| 1 | `python build_dataset.py` | `data/train.jsonl`, `data/val.jsonl` built from `profile.py` |
| 2 | `.\.venv\Scripts\python train_lora.py` | LoRA adapter in `out/lora` |
| 3 | `.\.venv\Scripts\python merge_lora.py` | merged model in `out/merged` |
| 4 | `.\.venv\Scripts\python test_merged.py` | sample answers to eyeball |
| 5 | `.\convert_gguf.ps1` | `out/portfolio-q4_k_m.gguf` |
| 6 | `.\serve_local.ps1`, then `$env:LOCAL_LLM_URL="http://127.0.0.1:8080"` and run the site | test the chat locally |
| 6b | `python test_server.py` (while the server runs) | questions sent through `profile.py`'s own chat function |
| 7 | `hf auth login`, then `.\.venv\Scripts\python upload_hf.py your-user/portfolio-comms` | model on Hugging Face |

llama.cpp is pinned to build `b12823` in `convert_gguf.ps1` and `vm_setup.sh` (override with `LLAMA_TAG`).
Change the base model with `$env:BASE_MODEL = "..."` before steps 2-3 (must be a chat/instruct model).
Retrain whenever the resume data in `profile.py` changes: step 1, 2, 3, 5, 7.

## On the VM

1. Commit and push the portfolio (this folder's code + the new `profile.py`), then on the VM: `cd ~/portfolio && git pull`.
2. `bash ~/portfolio/model/vm_setup.sh your-user/portfolio-comms`
   (adds 2 GB swap, installs llama.cpp server, downloads the model, starts `llm.service` on 127.0.0.1:8080,
   sets `LOCAL_LLM_URL` for the portfolio service and restarts it).

## How the site uses it

`profile.py` -> `/api/chat`: if `LOCAL_LLM_URL` is set it asks the local model (max 8 messages per minute per
visitor); if that fails it falls back to Anthropic (when `ANTHROPIC_API_KEY` exists) and then to the keyword
replies. With `LOCAL_LLM_URL` unset (for example on Render) nothing changes.

`_system_prompt(True)` in `profile.py` (about 1,900 tokens: the short prompt plus a fact sheet built from `PROFILE_DATA` / `MLOPS_DATA`) is the exact prompt the
model is trained on and receives at run time, so it can copy facts instead of guessing. The Anthropic path keeps the short prompt.
If you edit `_system_prompt`, `_facts_block` or the resume data, rebuild the data and retrain.