#!/usr/bin/env bash
# Plattformübergreifender Druck-PDF-Export (macOS / Linux) via LibreOffice + pypdf
# Entfernt eventuelle PDF-Lesezeichen (KDP-Richtlinie: 0 Bookmarks) und meldet die Seitenzahl.
#
# Verwendung:
#   bash scripts/export_print_pdf.sh build/mein_buch_KDP_PRINT.docx build/mein_buch_KDP_PRINT.pdf

set -euo pipefail

if [ "$#" -lt 2 ]; then
  echo "Verwendung: $0 <eingabe.docx> <ausgabe.pdf>" >&2
  exit 2
fi

DOCX_PATH="$1"
PDF_PATH="$2"
OUT_DIR="$(dirname "$PDF_PATH")"
mkdir -p "$OUT_DIR"

if command -v soffice >/dev/null 2>&1; then
  SOFFICE="soffice"
elif command -v libreoffice >/dev/null 2>&1; then
  SOFFICE="libreoffice"
elif [ -x "/Applications/LibreOffice.app/Contents/MacOS/soffice" ]; then
  SOFFICE="/Applications/LibreOffice.app/Contents/MacOS/soffice"
else
  echo "FEHLER: LibreOffice (soffice) nicht gefunden. Bitte installieren (z. B. brew install --cask libreoffice)." >&2
  exit 1
fi

TMP_DIR="$(mktemp -d)"
trap 'rm -rf "$TMP_DIR"' EXIT

"$SOFFICE" --headless --convert-to "pdf:writer_pdf_Export:SelectPdfVersion=1" --outdir "$TMP_DIR" "$DOCX_PATH" >/dev/null
BASE_PDF="$TMP_DIR/$(basename "${DOCX_PATH%.*}").pdf"

if [ ! -f "$BASE_PDF" ]; then
  echo "FEHLER: PDF-Konvertierung fehlgeschlagen ($BASE_PDF nicht erzeugt)." >&2
  exit 1
fi

python3 - "$BASE_PDF" "$PDF_PATH" <<'PY'
import sys
from pypdf import PdfReader, PdfWriter

src, dst = sys.argv[1], sys.argv[2]
reader = PdfReader(src)
writer = PdfWriter()
for page in reader.pages:
    writer.add_page(page)

# Explizit ohne Lesezeichen (KDP "no bookmarks") speichern
with open(dst, "wb") as f:
    writer.write(f)

check = PdfReader(dst)
pages = len(check.pages)
bookmarks = len(check.outline) if getattr(check, "outline", None) else 0
print(f"OK: {dst} ({pages} Seiten, {bookmarks} Lesezeichen)")
if bookmarks != 0:
    sys.exit(1)
PY
