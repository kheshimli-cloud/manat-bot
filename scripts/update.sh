#!/usr/bin/env bash
# Git-dən son kodu çəkib botu yenidən qurur.
# İstifadə: bash scripts/update.sh
set -euo pipefail

cd "$(dirname "$0")/.."
git pull
docker compose up -d --build
docker image prune -f
docker compose ps
