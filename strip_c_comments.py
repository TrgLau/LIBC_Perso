#!/usr/bin/env python3
"""
Supprime les commentaires C/C++ (// et /* */) dans les fichiers du répertoire courant
et des sous-répertoires. Les commentaires dans les chaînes et caractères littéraux sont conservés.

Usage:
  python strip_c_comments.py              # applique les changements
  python strip_c_comments.py --dry-run    # affiche les fichiers qui seraient modifiés
"""

from __future__ import annotations

import argparse
import os
import sys
from pathlib import Path

DEFAULT_EXTENSIONS = {".c", ".h", ".cc", ".cpp", ".cxx", ".hpp", ".hh", ".inl", ".ipp"}
SKIP_DIR_NAMES = {
    ".git",
    ".svn",
    "__pycache__",
    ".venv",
    "venv",
    "node_modules",
    "build",
    "cmake-build-debug",
    "cmake-build-release",
    "out",
    "dist",
    "debug",
    ".vs",
    ".idea",
}


def strip_c_style_comments(text: str) -> str:
    """Retire // et /* */ sans toucher au contenu des "..." et '...' (échappements basiques)."""
    out: list[str] = []
    i = 0
    n = len(text)
    # 0=code, 1=//, 2=/* */, 3=chaîne ", 4=caractère '
    state = 0

    while i < n:
        c = text[i]

        if state == 0:
            if c == "/" and i + 1 < n:
                nxt = text[i + 1]
                if nxt == "/":
                    state = 1
                    i += 2
                    continue
                if nxt == "*":
                    state = 2
                    i += 2
                    continue
            if c == '"':
                state = 3
                out.append(c)
                i += 1
                continue
            if c == "'":
                state = 4
                out.append(c)
                i += 1
                continue
            out.append(c)
            i += 1

        elif state == 1:  # // ... jusqu'à fin de ligne
            if c == "\n":
                out.append(c)
                state = 0
            i += 1

        elif state == 2:  # /* ... */ — garde les \n pour ne pas décaler les numéros de ligne
            if c == "*" and i + 1 < n and text[i + 1] == "/":
                state = 0
                i += 2
                if out and out[-1] not in " \t\n\r":
                    out.append(" ")
                continue
            if c == "\n":
                out.append("\n")
            i += 1

        elif state == 3:  # chaîne
            out.append(c)
            if c == "\\" and i + 1 < n:
                out.append(text[i + 1])
                i += 2
                continue
            if c == '"':
                state = 0
            i += 1

        elif state == 4:  # caractère
            out.append(c)
            if c == "\\" and i + 1 < n:
                out.append(text[i + 1])
                i += 2
                continue
            if c == "'":
                state = 0
            i += 1

    return "".join(out)


def iter_source_files(root: Path, extensions: set[str]) -> list[Path]:
    files: list[Path] = []
    root = root.resolve()
    for dirpath, dirnames, filenames in os.walk(root, topdown=True):
        dirnames[:] = [d for d in dirnames if d not in SKIP_DIR_NAMES]
        for name in filenames:
            p = Path(dirpath) / name
            if p.suffix.lower() in extensions:
                files.append(p)
    return sorted(files)


def main() -> int:
    parser = argparse.ArgumentParser(description="Supprime les commentaires C/C++ (récursif).")
    parser.add_argument(
        "--root",
        type=Path,
        default=Path.cwd(),
        help="Répertoire racine (défaut : répertoire courant)",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Ne pas écrire, seulement lister les fichiers modifiés",
    )
    parser.add_argument(
        "--ext",
        nargs="*",
        default=sorted(DEFAULT_EXTENSIONS),
        help="Extensions à traiter (défaut : %(default)s)",
    )
    args = parser.parse_args()
    root = args.root.resolve()
    extensions = {e if e.startswith(".") else "." + e for e in args.ext}

    if not root.is_dir():
        print(f"Erreur : {root} n'est pas un répertoire.", file=sys.stderr)
        return 1

    changed = 0
    for path in iter_source_files(root, extensions):
        try:
            raw = path.read_text(encoding="utf-8")
        except (OSError, UnicodeDecodeError) as e:
            print(f"Ignoré (lecture) : {path} ({e})", file=sys.stderr)
            continue
        new = strip_c_style_comments(raw)
        if new == raw:
            continue
        changed += 1
        rel = path.relative_to(root)
        if args.dry_run:
            print(f"[dry-run] serait modifié : {rel}")
        else:
            path.write_text(new, encoding="utf-8")
            print(f"Modifié : {rel}")

    if args.dry_run:
        print(f"Total : {changed} fichier(s) à modifier.")
    else:
        print(f"Total : {changed} fichier(s) modifié(s).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
