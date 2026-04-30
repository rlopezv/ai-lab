#!/usr/bin/env bash
set -euo pipefail

docker system df
echo "Limpieza segura: imágenes sin usar, contenedores parados, redes sin usar."
docker system prune -f
