from __future__ import annotations

import argparse
import hashlib
import json
import shutil
import sys
from dataclasses import asdict, dataclass
from datetime import datetime
from pathlib import Path
from typing import Iterable

from cryptography.fernet import Fernet, InvalidToken


DOCUMENTS_DIR = Path.home() / "Documents"
LAB_DIR = DOCUMENTS_DIR / "TP_LAB_RAMSOM"
TARGET_DIR = DOCUMENTS_DIR / "TestRamsom"

KEY_FILE = LAB_DIR / "tp_lab_key.txt"
MANIFEST_FILE = LAB_DIR / "manifest.json"
DECRYPT_OUTPUT_DIR = LAB_DIR / "decrypted_output" / "TestRamsom"

ENCRYPTED_EXTENSION = ".tpenc"


@dataclass(frozen=True)
class FileEntry:
    original_path: str
    encrypted_path: str
    original_sha256: str
    original_size: int
    encrypted_size: int


@dataclass(frozen=True)
class Manifest:
    created_at: str
    lab_dir: str
    target_dir: str
    encrypted_extension: str
    files: list[FileEntry]


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def now_iso() -> str:
    return datetime.now().isoformat(timespec="seconds")


def fail(message: str) -> None:
    print(f"[ERREUR] {message}", file=sys.stderr)
    raise SystemExit(1)


def ensure_lab_dirs() -> None:
    LAB_DIR.mkdir(parents=True, exist_ok=True)
    DECRYPT_OUTPUT_DIR.mkdir(parents=True, exist_ok=True)


def ensure_safe_target() -> None:
    documents = DOCUMENTS_DIR.resolve()
    target = TARGET_DIR.resolve()

    if not documents.exists():
        fail(f"Le dossier Documents n'existe pas : {documents}")

    if not TARGET_DIR.exists():
        fail(
            f"Le dossier cible n'existe pas : {TARGET_DIR}\n"
            f"Crée-le avec : python3 src/tp_lab_crypto.py init"
        )

    if not TARGET_DIR.is_dir():
        fail(f"La cible doit être un dossier : {TARGET_DIR}")

    if target.parent != documents:
        fail("Sécurité TP : la cible doit être directement dans ~/Documents.")

    if target.name != "TestRamsom":
        fail("Sécurité TP : la cible doit s'appeler exactement TestRamsom.")


def load_or_create_key() -> bytes:
    ensure_lab_dirs()

    if KEY_FILE.exists():
        content = KEY_FILE.read_text(encoding="utf-8").strip()
        if not content.startswith("KEY="):
            fail(f"Format invalide dans {KEY_FILE}. Attendu : KEY=<clé>")
        return content.removeprefix("KEY=").strip().encode("utf-8")

    key = Fernet.generate_key()
    KEY_FILE.write_text(f"KEY={key.decode('utf-8')}\n", encoding="utf-8")
    KEY_FILE.chmod(0o600)

    print(f"[OK] Clé créée : {KEY_FILE}")
    return key


def load_key() -> bytes:
    if not KEY_FILE.exists():
        fail(
            f"Clé introuvable : {KEY_FILE}\n"
            "Lance d'abord : python3 src/tp_lab_crypto.py encrypt"
        )

    content = KEY_FILE.read_text(encoding="utf-8").strip()

    if not content.startswith("KEY="):
        fail(f"Format invalide dans {KEY_FILE}. Attendu : KEY=<clé>")

    return content.removeprefix("KEY=").strip().encode("utf-8")


def iter_target_files() -> Iterable[Path]:
    for path in sorted(TARGET_DIR.rglob("*")):
        if not path.is_file():
            continue

        if path.name.endswith(ENCRYPTED_EXTENSION):
            continue

        yield path


def save_manifest(manifest: Manifest) -> None:
    payload = {
        "created_at": manifest.created_at,
        "lab_dir": manifest.lab_dir,
        "target_dir": manifest.target_dir,
        "encrypted_extension": manifest.encrypted_extension,
        "files": [asdict(file_entry) for file_entry in manifest.files],
    }

    MANIFEST_FILE.write_text(
        json.dumps(payload, indent=2, ensure_ascii=False),
        encoding="utf-8",
    )

    print(f"[OK] Manifest écrit : {MANIFEST_FILE}")


def load_manifest() -> Manifest:
    if not MANIFEST_FILE.exists():
        fail(
            f"Manifest introuvable : {MANIFEST_FILE}\n"
            "Lance d'abord : python3 src/tp_lab_crypto.py encrypt"
        )

    raw = json.loads(MANIFEST_FILE.read_text(encoding="utf-8"))

    files = [
        FileEntry(
            original_path=item["original_path"],
            encrypted_path=item["encrypted_path"],
            original_sha256=item["original_sha256"],
            original_size=int(item["original_size"]),
            encrypted_size=int(item["encrypted_size"]),
        )
        for item in raw.get("files", [])
    ]

    return Manifest(
        created_at=raw["created_at"],
        lab_dir=raw["lab_dir"],
        target_dir=raw["target_dir"],
        encrypted_extension=raw["encrypted_extension"],
        files=files,
    )


def init_lab() -> None:
    ensure_lab_dirs()
    TARGET_DIR.mkdir(parents=True, exist_ok=True)

    samples = {
        TARGET_DIR / "document_test_1.txt": (
            "Ceci est un fichier de test numéro 1.\n"
            "Il sert au TP de chiffrement/déchiffrement contrôlé.\n"
        ),
        TARGET_DIR / "document_test_2.txt": (
            "Ceci est un fichier de test numéro 2.\n"
            "Aucune donnée réelle ne doit être placée dans ce dossier.\n"
        ),
        TARGET_DIR / "notes.txt": (
            "Notes de TP :\n"
            "- chiffrement de copies .tpenc\n"
            "- conservation des originaux\n"
            "- déchiffrement dans un dossier séparé\n"
        ),
    }

    for path, content in samples.items():
        if not path.exists():
            path.write_text(content, encoding="utf-8")
            print(f"[OK] Fichier créé : {path}")

    print()
    print("[OK] Lab initialisé.")
    print(f"Dossier projet : {LAB_DIR}")
    print(f"Dossier cible  : {TARGET_DIR}")


def encrypt_lab_files() -> None:
    ensure_lab_dirs()
    ensure_safe_target()

    key = load_or_create_key()
    cipher = Fernet(key)

    encrypted_entries: list[FileEntry] = []
    files = list(iter_target_files())

    if not files:
        print(f"[INFO] Aucun fichier à chiffrer dans : {TARGET_DIR}")
        return

    for original_file in files:
        relative_original = original_file.relative_to(TARGET_DIR)
        encrypted_file = original_file.with_name(original_file.name + ENCRYPTED_EXTENSION)

        if encrypted_file.exists():
            print(f"[SKIP] Déjà chiffré : {encrypted_file}")
            continue

        original_data = original_file.read_bytes()
        encrypted_data = cipher.encrypt(original_data)
        encrypted_file.write_bytes(encrypted_data)

        entry = FileEntry(
            original_path=str(relative_original),
            encrypted_path=str(encrypted_file.relative_to(TARGET_DIR)),
            original_sha256=sha256_bytes(original_data),
            original_size=len(original_data),
            encrypted_size=len(encrypted_data),
        )
        encrypted_entries.append(entry)

        print(f"[OK] Chiffré : {relative_original} -> {encrypted_file.name}")

    manifest = Manifest(
        created_at=now_iso(),
        lab_dir=str(LAB_DIR),
        target_dir=str(TARGET_DIR),
        encrypted_extension=ENCRYPTED_EXTENSION,
        files=encrypted_entries,
    )

    save_manifest(manifest)

    print()
    print("[RÉSUMÉ]")
    print(f"Fichiers chiffrés : {len(encrypted_entries)}")
    print(f"Clé              : {KEY_FILE}")
    print(f"Manifest         : {MANIFEST_FILE}")
    print("Originaux        : conservés")


def decrypt_lab_files() -> None:
    ensure_lab_dirs()
    ensure_safe_target()

    key = load_key()
    cipher = Fernet(key)
    manifest = load_manifest()

    if not manifest.files:
        print("[INFO] Le manifest ne contient aucun fichier.")
        return

    restored_count = 0

    for entry in manifest.files:
        encrypted_file = TARGET_DIR / entry.encrypted_path
        output_file = DECRYPT_OUTPUT_DIR / entry.original_path

        if not encrypted_file.exists():
            print(f"[SKIP] Fichier chiffré introuvable : {encrypted_file}")
            continue

        encrypted_data = encrypted_file.read_bytes()

        try:
            decrypted_data = cipher.decrypt(encrypted_data)
        except InvalidToken:
            print(f"[ERREUR] Clé invalide pour : {encrypted_file}")
            continue

        decrypted_hash = sha256_bytes(decrypted_data)

        if decrypted_hash != entry.original_sha256:
            print(f"[ERREUR] Hash différent après déchiffrement : {entry.original_path}")
            continue

        output_file.parent.mkdir(parents=True, exist_ok=True)
        output_file.write_bytes(decrypted_data)

        restored_count += 1
        print(f"[OK] Déchiffré : {entry.encrypted_path} -> {output_file}")

    print()
    print("[RÉSUMÉ]")
    print(f"Fichiers restaurés : {restored_count}")
    print(f"Sortie             : {DECRYPT_OUTPUT_DIR}")


def status() -> None:
    print("[STATUT TP]")
    print(f"Documents       : {DOCUMENTS_DIR}")
    print(f"Dossier projet  : {LAB_DIR}")
    print(f"Dossier cible   : {TARGET_DIR}")
    print(f"Clé             : {KEY_FILE}")
    print(f"Manifest        : {MANIFEST_FILE}")
    print(f"Sortie decrypt  : {DECRYPT_OUTPUT_DIR}")
    print()

    print(f"Projet existe   : {'oui' if LAB_DIR.exists() else 'non'}")
    print(f"Cible existe    : {'oui' if TARGET_DIR.exists() else 'non'}")
    print(f"Clé existe      : {'oui' if KEY_FILE.exists() else 'non'}")
    print(f"Manifest existe : {'oui' if MANIFEST_FILE.exists() else 'non'}")

    if TARGET_DIR.exists():
        normal_files = list(iter_target_files())
        encrypted_files = sorted(TARGET_DIR.rglob(f"*{ENCRYPTED_EXTENSION}"))

        print()
        print(f"Fichiers normaux : {len(normal_files)}")
        print(f"Fichiers .tpenc  : {len(encrypted_files)}")

        if encrypted_files:
            print()
            print("Fichiers chiffrés :")
            for file in encrypted_files:
                print(f"- {file.relative_to(TARGET_DIR)}")


def clean_generated_files() -> None:
    ensure_lab_dirs()
    ensure_safe_target()

    encrypted_files = sorted(TARGET_DIR.rglob(f"*{ENCRYPTED_EXTENSION}"))

    for file in encrypted_files:
        file.unlink()
        print(f"[OK] Supprimé : {file}")

    if MANIFEST_FILE.exists():
        MANIFEST_FILE.unlink()
        print(f"[OK] Supprimé : {MANIFEST_FILE}")

    if DECRYPT_OUTPUT_DIR.exists():
        shutil.rmtree(DECRYPT_OUTPUT_DIR)
        print(f"[OK] Supprimé : {DECRYPT_OUTPUT_DIR}")

    print()
    print("[OK] Nettoyage terminé.")
    print("La clé est conservée pour garder la reproductibilité du TP.")


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="TP contrôlé Ubuntu : chiffrement/déchiffrement d'un dossier de test.",
    )

    parser.add_argument(
        "command",
        choices=["init", "encrypt", "decrypt", "status", "clean"],
        help="Commande à exécuter.",
    )

    return parser.parse_args()


def main() -> None:
    args = parse_args()

    if args.command == "init":
        init_lab()
        return

    if args.command == "encrypt":
        encrypt_lab_files()
        return

    if args.command == "decrypt":
        decrypt_lab_files()
        return

    if args.command == "status":
        status()
        return

    if args.command == "clean":
        clean_generated_files()
        return

    fail("Commande inconnue.")


if __name__ == "__main__":
    main()
