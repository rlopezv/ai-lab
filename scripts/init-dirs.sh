#!/usr/bin/env bash
set -euo pipefail

mkdir -p \
  data/ollama \
  data/open-webui \
  data/qdrant \
  data/postgres \
  data/redis \
  data/minio \
  data/grafana \
  data/prometheus \
  data/mlflow \
  models/gguf \
  models/hf-cache \
  logs \
  backups

echo "Directorios inicializados."
