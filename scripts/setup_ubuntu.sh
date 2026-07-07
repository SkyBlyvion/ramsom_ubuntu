#!/usr/bin/env bash
set -euo pipefail

PROJECT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"

echo "[INFO] Projet : ${PROJECT_DIR}"

if ! command -v python3 >/dev/null 2>&1; then
  echo "[ERREUR] python3 est introuvable."
  echo "Installe-le avec : sudo apt update && sudo apt install -y python3 python3-venv python3-pip"
  exit 1
fi

if ! python3 -m venv --help >/dev/null 2>&1; then
  echo "[ERREUR] python3-venv est manquant."
  echo "Installe-le avec : sudo apt update && sudo apt install -y python3-venv"
  exit 1
fi

cd "${PROJECT_DIR}"

python3 -m venv .venv
. .venv/bin/activate

python -m pip install --upgrade pip
python -m pip install -r requirements.txt

echo "[OK] Installation terminée."
echo "Active l'environnement avec : source .venv/bin/activate"
