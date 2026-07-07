# TP LAB RAMSOM — Ubuntu Linux

Projet de lab contrôlé pour comprendre le principe de chiffrement/déchiffrement de fichiers dans un dossier de test.

Ce projet n'est pas un ransomware destructif :
- il ne chiffre que `~/Documents/TestRamsom` ;
- il refuse de fonctionner sur un autre dossier ;
- il ne supprime pas les fichiers originaux ;
- il ne se propage pas ;
- il ne crée aucune persistance ;
- il génère une clé locale dans le dossier du TP ;
- il restaure les fichiers dans un dossier séparé.

## Arborescence attendue

```txt
~/Documents/
├── TP_LAB_RAMSOM/
│   ├── tp_lab_key.txt
│   ├── manifest.json
│   └── decrypted_output/
│       └── TestRamsom/
└── TestRamsom/
    ├── document_test_1.txt
    ├── document_test_2.txt
    └── notes.txt
```

## Installation Ubuntu

Depuis le dossier du projet :

```bash
chmod +x scripts/setup_ubuntu.sh
./scripts/setup_ubuntu.sh
```

Puis active l'environnement Python :

```bash
source .venv/bin/activate
```

## Commandes

Initialiser le lab :

```bash
python3 src/tp_lab_crypto.py init
```

Voir le statut :

```bash
python3 src/tp_lab_crypto.py status
```

Chiffrer les fichiers de `~/Documents/TestRamsom` :

```bash
python3 src/tp_lab_crypto.py encrypt
```

Déchiffrer les fichiers `.tpenc` :

```bash
python3 src/tp_lab_crypto.py decrypt
```

Nettoyer uniquement les fichiers générés par le TP :

```bash
python3 src/tp_lab_crypto.py clean
```

## Makefile

Tu peux aussi utiliser :

```bash
make setup
make init
make status
make encrypt
make decrypt
make clean
```

## Fichiers générés

Clé locale :

```txt
~/Documents/TP_LAB_RAMSOM/tp_lab_key.txt
```

Manifest de chiffrement :

```txt
~/Documents/TP_LAB_RAMSOM/manifest.json
```

Sortie du déchiffrement :

```txt
~/Documents/TP_LAB_RAMSOM/decrypted_output/TestRamsom
```

## Sécurité du TP

Le programme contient plusieurs garde-fous :

1. La cible doit être exactement `~/Documents/TestRamsom`.
2. La cible doit être un dossier.
3. Le dossier cible doit être directement dans `~/Documents`.
4. Les fichiers originaux ne sont jamais supprimés.
5. Le déchiffrement ne réécrit pas dans le dossier original.
6. Les fichiers restaurés sont placés dans `decrypted_output`.
7. Les extensions chiffrées utilisent `.tpenc`.

## Exemple rapide

```bash
make setup
source .venv/bin/activate
make init
make status
make encrypt
make decrypt
```
