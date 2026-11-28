#!/usr/bin/env bash
# Run ON THE AZURE VM (Ubuntu, x86_64) as your normal user, after the GGUF is on Hugging Face:
#     bash ~/portfolio/model/vm_setup.sh your-hf-user/your-repo
# Adds 2 GB swap, installs the llama.cpp server, downloads the model, runs it as a service on
# 127.0.0.1:8080 and tells the portfolio service to use it. Nothing here costs extra.
set -euo pipefail

HF_REPO="${1:?usage: bash vm_setup.sh <hf-user/repo>}"
GGUF="${2:-portfolio-q4_k_m.gguf}"
LLM_DIR="$HOME/llm"

echo "== 1/5 swap (2 GB on the OS disk)"
if ! swapon --show | grep -q /swapfile; then
  sudo fallocate -l 2G /swapfile && sudo chmod 600 /swapfile && sudo mkswap /swapfile && sudo swapon /swapfile
  grep -q '^/swapfile' /etc/fstab || echo '/swapfile none swap sw 0 0' | sudo tee -a /etc/fstab >/dev/null
fi
echo 'vm.swappiness=10' | sudo tee /etc/sysctl.d/99-swappiness.conf >/dev/null && sudo sysctl -q -p /etc/sysctl.d/99-swappiness.conf

echo "== 2/5 tools"
sudo apt-get update -qq && sudo apt-get install -y -qq curl jq unzip ca-certificates >/dev/null

echo "== 3/5 llama.cpp server (prebuilt, no compiling)"
TAG="${LLAMA_TAG:-b12823}"      # same llama.cpp build as convert_gguf.ps1
mkdir -p "$LLM_DIR/bin" && cd "$LLM_DIR"
curl -fL -o llama-pkg.tar.gz "https://github.com/ggml-org/llama.cpp/releases/download/$TAG/llama-$TAG-bin-ubuntu-x64.tar.gz"
tar -xzf llama-pkg.tar.gz -C bin && rm -f llama-pkg.tar.gz
SERVER=$(find "$LLM_DIR/bin" -name llama-server -type f | head -n1)
[ -n "$SERVER" ] || { echo "llama-server not found after unpacking"; exit 1; }
chmod +x "$SERVER"; BIN_DIR=$(dirname "$SERVER")

echo "== 4/5 model from Hugging Face"
curl -fL ${HF_TOKEN:+-H "Authorization: Bearer $HF_TOKEN"} -o "$LLM_DIR/$GGUF" \
  "https://huggingface.co/$HF_REPO/resolve/main/$GGUF"

echo "== 5/5 services"
sudo tee /etc/systemd/system/llm.service >/dev/null <<EOF
[Unit]
Description=Small local LLM (llama.cpp) for the portfolio chat
After=network.target

[Service]
User=$USER
Environment=LD_LIBRARY_PATH=$BIN_DIR
ExecStart=$SERVER -m $LLM_DIR/$GGUF --host 127.0.0.1 --port 8080 -c 4096 -t 2 -np 1
Restart=always
Nice=5

[Install]
WantedBy=multi-user.target
EOF
sudo mkdir -p /etc/systemd/system/portfolio.service.d
printf '[Service]\nEnvironment=LOCAL_LLM_URL=http://127.0.0.1:8080\n' | sudo tee /etc/systemd/system/portfolio.service.d/llm.conf >/dev/null
sudo systemctl daemon-reload
sudo systemctl enable --now llm
sleep 8
curl -s http://127.0.0.1:8080/health || true
echo
sudo systemctl restart portfolio
sleep 3
echo "Warming up the model (reads the long prompt once, can take a minute)..."
curl -s -m 240 -X POST http://127.0.0.1:8000/api/chat -H "Content-Type: application/json" -d '{"message":"hi"}' || true
echo
free -h
echo "Done. Visitors now get fast replies because the prompt is cached; it is re-read only after a restart."