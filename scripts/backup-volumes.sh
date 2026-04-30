#!/usr/bin/env bash
set -euo pipefail

ts=$(date +%Y%m%d-%H%M%S)
mkdir -p backups
tar -czf "backups/ai-lab-data-${ts}.tar.gz" data
echo "Backup creado: backups/ai-lab-data-${ts}.tar.gz"
