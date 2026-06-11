#!/bin/sh
set -e

echo "=== Mise à jour VYGC depuis GitHub ==="
git pull origin main
docker compose up --build -d
docker compose ps
echo "=== Terminé ==="
