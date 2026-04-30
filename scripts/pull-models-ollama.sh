#!/usr/bin/env bash
set -euo pipefail

docker exec ai-lab-ollama ollama pull nomic-embed-text
docker exec ai-lab-ollama ollama pull llama3.2:3b

echo "Modelos base descargados."
