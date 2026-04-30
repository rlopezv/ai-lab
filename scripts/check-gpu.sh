#!/usr/bin/env bash
set -euo pipefail

echo "== Host / WSL GPU =="
nvidia-smi || true

echo
echo "== Docker GPU test =="
docker run --rm --gpus all nvidia/cuda:12.8.0-base-ubuntu24.04 nvidia-smi
