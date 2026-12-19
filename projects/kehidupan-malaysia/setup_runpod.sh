#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "$0")/../.." && pwd)"
cd "$ROOT"

if ! command -v nvidia-smi >/dev/null 2>&1; then
  echo "ERROR: NVIDIA GPU runtime not detected. Create a RunPod GPU Pod first."
  exit 1
fi

echo "== GPU =="
nvidia-smi

echo "== System dependencies =="
apt-get update
DEBIAN_FRONTEND=noninteractive apt-get install -y ffmpeg git git-lfs libgl1 libglib2.0-0
git lfs install

echo "== Python dependencies =="
python -m pip install --upgrade pip setuptools wheel
# Install the normal dependencies first; flash-attn is installed separately
# without build isolation so it can see the CUDA-enabled PyTorch in the Pod.
grep -v -E '^[[:space:]]*flash_attn([<=>].*)?$' requirements.txt > /tmp/wan2-requirements.txt
python -m pip install -r /tmp/wan2-requirements.txt
python -m pip install flash-attn --no-build-isolation
python -m pip install edge-tts "huggingface_hub[cli]"

echo "== Download Wan2.2 TI2V-5B weights =="
hf download Wan-AI/Wan2.2-TI2V-5B --local-dir ./Wan2.2-TI2V-5B

echo
echo "Setup complete. Run:"
echo "python projects/kehidupan-malaysia/generate_film.py --ckpt-dir ./Wan2.2-TI2V-5B"
