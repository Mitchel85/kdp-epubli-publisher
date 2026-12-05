#!/usr/bin/env bash
set -euo pipefail

REPO_URL="${1:-https://github.com/Mitchel85/kdp-epubli-publisher.git}"
TARGET_DIR="${2:-$HOME/.gemini/config/plugins/kdp-epubli-publisher}"

echo "=== KDP & epubli Self-Publishing Suite — Antigravity Installer ==="

mkdir -p "$(dirname "$TARGET_DIR")"

if [ -d "$TARGET_DIR/.git" ]; then
  echo "Plugin bereits vorhanden — aktualisiere via git pull..."
  git -C "$TARGET_DIR" pull --ff-only
elif [ -d "$TARGET_DIR" ]; then
  echo "Hinweis: Zielordner existiert bereits ohne .git ($TARGET_DIR)." >&2
  echo "Bitte Ordner sichern/entfernen oder manuell aktualisieren." >&2
  exit 1
else
  echo "Klone Repository nach $TARGET_DIR ..."
  git clone "$REPO_URL" "$TARGET_DIR"
fi

echo ""
echo "=== Integrations- & Systemcheck ==="
for rel in \
  "plugin.json" \
  "rules/AGENTS.md" \
  "skills/kdp-epubli-book-builder/SKILL.md" \
  "skills/kdp-epubli-marketing/SKILL.md"
do
  if [ -f "$TARGET_DIR/$rel" ]; then
    echo "  [OK]   $rel"
  else
    echo "  [FEHLT] $rel" >&2
    exit 1
  fi
done

if command -v python3 >/dev/null 2>&1; then
  echo "  [OK]   $(python3 --version)"
  if python3 -c "import pypdf" >/dev/null 2>&1; then
    echo "  [OK]   Python-Paket 'pypdf' installiert"
  else
    echo "  [INFO] Python-Paket 'pypdf' fehlt (für PDF-Preflight: pip3 install pypdf)"
  fi
else
  echo "  [INFO] Python 3.10+ nicht gefunden (für lokale Build-Skripte empfohlen)"
fi

echo ""
echo "Fertig! Plugin installiert unter:"
echo "  $TARGET_DIR"
echo "Öffne jetzt ein neues Gespräch in Antigravity (unter Customizations -> Plugins sofort sichtbar)."
