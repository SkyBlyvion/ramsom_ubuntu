#!/usr/bin/env bash
set -euo pipefail

TARGET_DIR="${HOME}/Documents/TestRamsom"

mkdir -p "${TARGET_DIR}"

cat > "${TARGET_DIR}/document_test_1.txt" <<'EOF'
Ceci est un fichier de test numéro 1.
Il sert au TP de chiffrement/déchiffrement contrôlé.
EOF

cat > "${TARGET_DIR}/document_test_2.txt" <<'EOF'
Ceci est un fichier de test numéro 2.
Aucune donnée réelle ne doit être placée dans ce dossier.
EOF

cat > "${TARGET_DIR}/notes.txt" <<'EOF'
Notes de TP :
- chiffrement de copies .tpenc
- conservation des originaux
- déchiffrement dans un dossier séparé
EOF

echo "[OK] Fichiers de test créés dans : ${TARGET_DIR}"
