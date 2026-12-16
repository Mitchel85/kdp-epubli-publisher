# Referenz: Buchformate, Maße, Impressum & Preflight (KDP & epubli)

## 1. Seiten- & Cover-Maße im Vergleich

| Plattform & Format | Innenteil-Format | Beschnitt (ohne Randabfall) | Cover-Formel / Beschnitt | Barcode-Position Rückseite |
|---|---|---|---|---|
| **KDP Taschenbuch** | `6 × 9 in` (`152,4 × 228,6 mm`) | `0` (Kein Beschnitt) | `0.125 + 6 + spine + 6 + 0.125` × `9.25 in` · Weiß: `pages_even × 0.002252 in` · Creme: `pages_even × 0.0025 in` | **Unten rechts** (`2,0 × 1,2 in`, `0,25 in` Rand) |
| **KDP Hardcover (Case Laminate)** | `6 × 9 in` (`152,4 × 228,6 mm`) | `0` (Kein Beschnitt) | **Immer aus KDP Cover Calculator ablesen!** (`height = 10.417 in`, `wrap = 0.591 in` rundum, Vorder-/Rückpappe `6.197 × 9.236 in`, Falz `0.394 in`) | **Unten rechts** (`0,25 in` seitlich, `0,375 in` unten) |
| **KDP Kindle eBook** | EPUB 3 (reflowable) | — | Frontcover JPG mind. `1600 × 2560 px` (ideal `1838 × 2775 px`, 300 dpi) | — |
| **epubli Softcover** | **DIN A5 hoch** (`148 × 210 mm`) | `0` (oder `3 mm` bei randabfallenden Bildern) | `3 + 148 + spine_mm + 148 + 3` × `216 mm` (`3 mm` Beschnitt rundum; `spine_mm` direkt nach Innenteil-Upload bei epubli ablesen; Seitenzahl wird auf 4er-Signatur aufgefüllt) | **Unten links** (`ca. 52 × 32 mm` freihalten!) |

---

## 2. Satzspiegel-Empfehlungen (Twips, `1 in = 1440 twips`, `1 cm = 566,93 twips`)

| Parameter | KDP `6 × 9 in` | epubli `DIN A5` (`14,8 × 21,0 cm`) |
|---|---|---|
| Seitenbreite (`PAGE_W`) | `8640` | `8391` |
| Seitenhöhe (`PAGE_H`) | `12960` | `11906` |
| Bundsteg innen (`MARGIN_INNER`) | `1080` (`0,75 in`, KDP-Min. `0,50 in`) | `1020` (`1,80 cm`) |
| Außenrand (`MARGIN_OUTER`) | `720` (`0,50 in`, KDP-Min. `0,25 in`) | `737` (`1,30 cm`) |
| Oben / Unten (`MARGIN_TOP/BOTTOM`) | `1296` (`0,90 in` inkl. Kopf-/Fußzeile) | `1134` (`2,00 cm`) |
| Satzspiegelbreite | `6840` (`12,07 cm`) | `6634` (`11,70 cm`) |

---

## 3. Impressum-Pflichtangaben (Deutschland)

### Für Amazon KDP (Taschenbuch & Hardcover)
- `© <JAHR> <AUTOR>. Alle Rechte vorbehalten.`
- `Erste Auflage <JAHR>`
- `ISBN: <KDP-ISBN> (Taschenbuch)` *(bzw. eigene Hardcover-ISBN bei der gebundenen Ausgabe – niemals die Taschenbuch-ISBN im Hardcover stehen lassen!)*
- Ladungsfähige Anschrift des Herausgebers/Autors (kein reines Postfach; alternativ c/o-Impressumsservice)
- E-Mail-Kontakt, Markenrechtshinweis, Haftungsausschluss, Bild-/Quellennachweis

### Für epubli (zusätzliche Pflichtangaben – sonst Ablehnung!)
- **Keine KDP-ISBN!** (Entweder leer lassen bis zur epubli-ISBN-Zuweisung oder eigene/epubli-ISBN eintragen.)
- Eigene ladungsfähige Anschrift des Autors/Verlegers.
- **Herstellerangabe:** `Druck und Distribution im Auftrag des Autors: epubli – ein Service der neopubli GmbH, Köpenicker Straße 154a, 10997 Berlin`
- **EU-Produktsicherheitsverordnung (GPSR, Pflicht seit Dez. 2024):** `Kontaktadresse nach EU-Produktsicherheitsverordnung (GPSR): produktsicherheit@epubli.com`

---

## 4. Preflight-Checkliste vor jedem Upload

1. **Seitenzahl & Rücken:** Stimmt die berechnete Cover-Seitenzahl mit `EXACT_PAGES` (aufgerundet auf gerade Zahl bei KDP bzw. 4er-Signatur bei epubli) überein?
2. **Cover-Prüfung:** PDF-Größe auf `±0,01 in` / `±0,2 mm` exakt? Rückentext erst ab 80 Seiten? Barcode-Freihaltezone an der richtigen Seite (KDP rechts / epubli links)?
3. **PDF-Technik:** Alle Schriften eingebettet, keine Transparenzen, `0` PDF-Lesezeichen (`CreateBookmarks = 0`), keine Beschnittmarken im Innenteil.
4. **Typografie:** Keine am Text klebenden Kastentitel, keine Hurenkinder (Überschrift + 1 Zeile), keine Silbentrennung mitten in Dateinamen/Code.
5. **Inhalt & Konsistenz:** Titel & Untertitel zeichengenau gleich auf Cover, Titelei und Plattform; alle Abbildungs-, Tabellen- und Abschnittsverweise gültig; keine KI-Meta-Kommentare; alle URLs erreichbar (HTTP 200).
6. **10-%-Leseprobe prüfen:** Erste ~10 % der finalen Druck-PDF und EPUB-Datei prüfen — startet der eigentliche Problem-Hook/Mehrwert möglichst früh (Impressum & Autorenvita idealerweise ans Buchende geschoben)?
7. **Preisbindung (DE):** Bruttopreis des Taschenbuchs bei KDP und epubli auf den Cent identisch! (Nettopreis bei KDP DE = `Brutto / 1,07`, z. B. `19,99 € / 1,07 = 18,68 €`).
