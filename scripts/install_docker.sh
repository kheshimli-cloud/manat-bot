#!/usr/bin/env bash
# Ubuntu VM-də Docker və Docker Compose-u quraşdırır.
# İstifadə: bash scripts/install_docker.sh
set -euo pipefail

sudo apt-get update
sudo apt-get install -y ca-certificates curl git

# Docker-in rəsmi repozitoriyasını əlavə edirik
sudo install -m 0755 -d /etc/apt/keyrings
sudo curl -fsSL https://download.docker.com/linux/ubuntu/gpg -o /etc/apt/keyrings/docker.asc
sudo chmod a+r /etc/apt/keyrings/docker.asc
echo "deb [arch=$(dpkg --print-architecture) signed-by=/etc/apt/keyrings/docker.asc] \
https://download.docker.com/linux/ubuntu $(. /etc/os-release && echo "$VERSION_CODENAME") stable" \
  | sudo tee /etc/apt/sources.list.d/docker.list > /dev/null

sudo apt-get update
sudo apt-get install -y docker-ce docker-ce-cli containerd.io docker-buildx-plugin docker-compose-plugin

# VM açılanda Docker özü işə düşsün
sudo systemctl enable --now docker

# sudo yazmadan docker əmrlərini işlətmək üçün
sudo usermod -aG docker "$USER"

echo "✅ Docker quruldu. Dəyişikliyin işləməsi üçün bir dəfə çıxıb yenidən daxil olun (və ya: newgrp docker)."
