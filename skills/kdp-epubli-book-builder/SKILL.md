---
name: kdp-epubli-book-builder
description: >-
  End-to-End Buchbau- und Produktions-Skill (themenneutral) für Amazon KDP
  (Taschenbuch 6x9, gebundene Hardcover-Ausgabe, Kindle EPUB 3) und epubli
  (DIN A5 Softcover für deutschen Buchhandel / VLB / Thalia). Aktivieren, wenn
  der Nutzer ein Buch neu aufsetzen, aus Markdown-Kapiteln druckfertige PDFs,
  Wraparound-Cover oder EPUBs bauen, ein Lektorat/Preflight durchführen oder
  Dateien bei Amazon KDP bzw. epubli hochladen möchte.
---

# KDP & epubli Book Builder (End-to-End Produktions-Workflow)

Dieser Skill führt dich und den Nutzer zuverlässig von der ersten Buchidee bzw. den Markdown-Kapiteln bis zu **100 % druckfertigen, prüffähigen Dateien** für **Amazon KDP** (eBook, Taschenbuch, Hardcover) und **epubli** (deutscher Buchhandel / VLB / Thalia / Hugendubel). Er ist vollständig **themenneutral** aufgebaut.

Alle Detail-Spezifikationen (Maße, Papierstärken, Impressumspflichten, Lektorats-Checkliste) liegen in `references/formats_and_impressum.md`. Alle wiederverwendbaren Vorlage-Skripte liegen in `scripts/`.

---

## Phase 1: Neues Buchprojekt sauber initialisieren

Wenn der Nutzer ein neues Buch startet, lege im Projektordner folgende Struktur an (nutze `scripts/book_config.example.json` als Vorlage):

```text
<buchprojekt>/
├── book_config.json           # Zentrale Metadaten: Titel, Untertitel, Autor, Farben, ISBNs, Klappentext
├── book_graph.json            # Buch-Abhängigkeitsgraph: Kapitel, Konzepte/Figuren, Regeln & Sperrliste
├── DEPENDENCY_GRAPH.md        # Automatisch gerendertes Steuerungs-Cockpit (Mermaid + Wortbudget-Matrix)
├── kapitel/
│   ├── 00_titelei_impressum_einleitung.md
│   ├── 01_kapitel_eins.md
│   └── ...
├── abbildungen/               # Hochauflösende PNGs (mind. 1500 px breit = 300+ dpi!)
├── cover/
│   └── front_cover.jpg        # 300 dpi Frontcover (mind. 1838 × 2775 px für 6×9 in)
└── build/                     # Automatisch erzeugte Enddateien (KDP & epubli)
```

### Der Clou: Buch-Abhängigkeitsgraph (`book_graph.json` + `graph_tool.py`)
Bei langen Büchern verlieren Autor und KI leicht den Überblick: Begriffe werden doppelt eingeführt, Figuren/Beispiele widersprechen sich, verworfene Arbeitstitel rutschen wieder rein oder die Anrede springt von „Sie“ auf „Du“. **Deshalb wird jedes Buchprojekt über einen maschinenlesbaren Abhängigkeitsgraphen gesteuert** (Vorlage: `scripts/book_graph.example.json`, Werkzeug: `scripts/graph_tool.py`):
- **Knoten (`nodes`):** `chapter` (inkl. Ziel-Wortbudget & Dateipfad), `metaphor`/`concept` (Leitbilder/Kernkonzepte), `use_case`/`character` (durchgehende Fallbeispiele oder Romanfiguren), `artifact` (Werkzeuge/Schauplätze), `decision` (verbindliche Fach-/Stilregeln) und `discarded` (**Sperrliste** mit `forbidden_terms` für gestrichene Namen, alte Arbeitstitel, `TODO`s).
- **Gerichtete Kanten (`edges`):** `INTRODUCES` (erstmalige Einführung), `USES`, `EXTENDS`, `DEPENDS_ON`.
- **3 Kommandos im Schreib- & Änderungsalltag:**
  1. **Vor jedem Umbau (`impact`):** `python scripts/graph_tool.py impact <NODE_ID> --graph book_graph.json` → berechnet sofort den **Blast-Radius** (alle aufwärts und abwärts betroffenen Kapitel), bevor du ein Konzept, eine Figur, eine Kennzahl oder eine Kapitelstruktur änderst!
  2. **Nach jedem Kapitel (`render`):** `python scripts/graph_tool.py render --graph book_graph.json` → aktualisiert `DEPENDENCY_GRAPH.md` mit farbkodiertem **Mermaid-Graphen**, **Ist-vs.-Ziel-Wortbudget-Matrix** und allen Tabellen.
  3. **Vor jedem Build (`validate`):** `python scripts/graph_tool.py validate --graph book_graph.json` → prüft automatisch **Sperrliste**, **Anrede-Konsistenz** (`salutation_mode`: `Sie`, `Du` oder `none`), **Einführungsreihenfolge** (`USES`/`EXTENDS` nie vor `INTRODUCES`) und **Wortbudget-Abweichungen**.

### Goldene Regeln beim Schreiben & Strukturieren
1. **Single Source of Truth:** Alles wird in `kapitel/*.md` geschrieben. Keine manuellen Korrekturen in Word-DOCX-Dateien – sonst gehen sie beim nächsten Build verloren!
2. **Klare Überschriften-Hierarchie:** `#` = Buchtitel / Kapitel (H1), `##` = Abschnitte (H2, erscheinen im 2-stufigen Inhaltsverzeichnis), `###` = Unterabschnitte (H3). Alles, was im Inhaltsverzeichnis sichtbar sein soll (z. B. ein Startplan oder Bonus-Abschnitt), muss H2 (`##`) sein.
3. **Kastentitel in Blockquotes:** Fette Kastentitel (`> **Hinweis: Titel**`) auf einer eigenen Zeile schreiben – `scripts/md_parse.py` trennt sie automatisch als eigenen Absatz vom Fließtext, damit Titel nie am Text kleben.
4. **Abbildungen:** Immer auf 300+ dpi anlegen (bei 4,75 in Satzspiegel mind. `1425 px` breit, ideal `2000–2500 px`), überflüssigen Weißraum rundum abschneiden, Schriftgrößen so wählen, dass sie im 6×9-Taschenbuch ohne Lupe lesbar sind.
5. **10-%-Leseproben-Engineering (Conversion-Turbo!):** Amazon zeigt in der Online-/Mobile-Leseprobe rund die ersten **10 %** des Buches. Bestehen die ersten 4–6 Seiten aus Schmutztitel, mehrseitigem Impressum, Haftungsausschluss, Widmung und Leerseiten, springen mobile Käufer ab, bevor sie eine einzige Zeile Mehrwert sehen! **Best Practice:** Nach dem kompakten Titelblatt sofort mit dem **Inhaltsverzeichnis** und unmittelbar danach mit der **Einleitung / dem Problem-Hook** starten — **Über den Autor & Impressum sauber als letzten Abschnitt ans Buchende** (hinter den Anhang) schieben! *(In Deutschland, bei KDP und epubli 100 % zulässig; zudem bleibt die Gesamtseitenzahl beim Verschieben i. d. R. stabil, sodass vorhandene Cover oft sogar auf den Millimeter weiterpassen.)*
6. **Erwartungsmanagement & Recht:** Keine pauschalen Rechts-/Heil-/Erfolgsversprechen; bei Fachbüchern im Impressum klaren Haftungsausschluss und Urheberrechtshinweis aufnehmen.

---

## Phase 2: Lektorat & Qualitäts-Preflight (vor dem ersten Upload)

Bevor das Buch bei KDP oder epubli landet, prüfe in dieser Reihenfolge:
1. **Abhängigkeitsgraph-Check (`graph_tool.py validate`):** Zuerst `python scripts/graph_tool.py render --graph book_graph.json` laufen lassen (`0` Sperrlisten-Treffer, `0` Anrede-Verstöße, `0` Reihenfolge-Fehler, Wortbudget im Blick).
2. **Inhaltlicher Roter Faden & Stringenz:** Stimmen alle Zahlen, Beispiele, Fachbegriffe, Abbildungs-/Tabellennummern und Abschnittsverweise? Keine widersprüchlichen Aussagen zwischen Einleitung, Kapiteln und Anhang.
3. **Keine KI-Meta-Reste:** Prüfe mit Regex auf Überbleibsel wie `TODO`, `Platzhalter`, `Hinweis für den Autor`, `hier Grafik einfügen`, doppelte Markdown-Sternchen `**`.
4. **Typografie & Umbruch (maschinell prüfen):**
   - `0` PDF-Lesezeichen (`CreateBookmarks = 0` beim Export – KDP-Richtlinie „no bookmarks“).
   - Keine Silbentrennung in Dateinamen, URLs oder Inline-Code (im DOCX per `<w:noProof/><w:lang w:val="zxx"/>`).
   - Keine Hurenkinder (Überschrift + 1 einsame Zeile am Seitenende → `keepNext` + `keepLines`).
   - Kompakte Codeblöcke und kurze Tabellen (`<= 7` Zeilen) möglichst nicht über Seitengrenzen zerreißen.
5. **Umgang mit externen KI-Lektoraten:** Wenn der Nutzer PDF-Gutachten anderer KIs einspielt, **immer jede einzelne Behauptung gegen das echte Markdown & den echten PDF-Textlayer (`pypdf`) verifizieren** – fremde KIs melden häufig eigene OCR-/Extraktionsfehler (z. B. `0` statt `O`, `1` statt `l`, Phantom-Leerzeichen neben Inline-Code oder LaTeX-Artefakte) als Buchfehler!

---

## Phase 3: Produktions-Pipeline (alle 4 Formate aus einer Quelle)

### Schritt 3A: Amazon KDP Taschenbuch (`6 × 9 in`, weißes Papier)
1. Gesamtmanuskript zusammenbauen: `python scripts/build_manuscript.py --config book_config.json`
2. Druck-DOCX bauen: `python scripts/build_print_docx.py --config book_config.json --format kdp`
3. Druck-PDF exportieren (0 Bookmarks, PDF/A):
   - **Windows (Word COM, aktualisiert TOC):** `powershell -ExecutionPolicy Bypass -File scripts/export_print_pdf.ps1 -DocxPath build/<slug>_KDP_PRINT.docx -PdfPath build/<slug>_KDP_PRINT.pdf`
   - **macOS / Linux (LibreOffice + `pypdf`):** `bash scripts/export_print_pdf.sh build/<slug>_KDP_PRINT.docx build/<slug>_KDP_PRINT.pdf`
   - **WICHTIG (Renderer-Pinning):** Word (Windows) und LibreOffice (macOS/Linux) nutzen unterschiedliche Schriftmetriken und Silbentrennungs-Engines — dieselbe `.docx` ergibt auf beiden Systemen oft leicht unterschiedliche Seitenzahlen! Deshalb pro Buchprojekt **einen festen Renderer (`pdf_renderer` in `book_config.json`) pinnen** und nach jedem Export auf einer anderen Maschine/anderem Renderer **zwingend das Cover neu bauen**.
4. Taschenbuch-Umschlag **direkt aus der finalen Druck-PDF** bauen (liest `EXACT_PAGES` automatisch per `pypdf` aus und rundet ungerade Seitenzahlen wie KDP auf die nächste gerade Zahl auf):
   `python scripts/build_wraparound_cover.py --config book_config.json --mode kdp_paperback --pdf build/<slug>_KDP_PRINT.pdf`
   - Prüft die PDF-Seitengröße per `pypdf` auf `±0.000 in` Abweichung (`12.25 + spine_in × 9.25 in`).
   - Hält das KDP-Barcodefeld (`2,0 × 1,2 in` unten rechts auf der Rückseite, `0,25 in` Rand) transparent frei.
   - **Visuelle Kontrolle:** Generiertes Preview-PNG immer per Bild-Ansicht prüfen!

### Schritt 3B: Amazon KDP Kindle eBook (EPUB 3)
1. EPUB 3 direkt aus dem Gesamtmanuskript + Frontcover bauen:
   `python scripts/build_epub.py --config book_config.json`
2. Prüfen: `0` rohe Markdown-Reste, alle Kapitel + Cover + Navigation (`nav.xhtml` + `toc.ncx`) + Bilder enthalten.

### Schritt 3C: Amazon KDP Gebundene Ausgabe (Hardcover / Case Laminate)
**Wichtige Zweistufen-Reihenfolge (verhindert 100 % der KDP-Ablehnungen!):**
1. Zuerst in KDP auf **„+ Hardcover erstellen“** klicken → Details übernehmen → auf der Inhalt-Seite **„Kostenlose KDP-ISBN erhalten“** klicken und die **exakte Hardcover-ISBN** notieren → als Entwurf speichern.
2. Im offiziellen **KDP Cover Calculator** (`https://kdp.amazon.com/cover-calculator`) exakt eingeben: `Hardcover · Black & white · White paper · Left to right · Inches · 6 × 9 in · <pages_even>` → **Full Cover Width, Full Cover Height (`10.417 in`), Spine Width, Wrap (`0.591 in`)** exakt ablesen!
3. Hardcover-Innenteil mit der neuen Hardcover-ISBN im Impressum bauen (KDP-Taschenbuch-ISBN darf NICHT im Hardcover stehen!):
   `python scripts/build_print_docx.py --config book_config.json --format kdp_hardcover --isbn <HARDCOVER_ISBN>` + Word-PDF-Export.
4. Hardcover-Umschlag exakt auf die KDP-Calculator-Maße bauen:
   `python scripts/build_wraparound_cover.py --config book_config.json --mode kdp_hardcover --width-in <FULL_W> --height-in <FULL_H> --spine-in <SPINE_IN>`
   - **Frontcover-Trick beim Hardcover:** Wegen des `0,591 in` Einschlags (Wrap) das Frontcover **nicht** blind per `object-fit: cover` über die gesamte Fläche ziehen (sonst rutscht der Titel in den Einschlag!), sondern den Hintergrund im exakten Kanten-Farbverlauf des Covers anlegen und das Cover-Artwork zentriert auf der sichtbaren Vorderpappe (`6,197 × 9,236 in`) platzieren!
5. Beide Dateien hochladen → Print Previewer (`0` Fehler) → Preis als **Preisanker** ca. `+10 €` über dem Taschenbuch setzen (z. B. `29,99 €` brutto = `28,03 €` netto bei 7 % DE-MwSt.).

### Schritt 3D: epubli Softcover (DIN A5 – für VLB, Thalia, Hugendubel & lokalen Buchhandel)
**Warum zusätzlich epubli (0 € Grundgebühr)?**
Amazon KDP „Erweiterter Vertrieb“ listet **nicht** im deutschen VLB (Verzeichnis Lieferbarer Bücher). Über epubli (ohne eBook, solange KDP Select läuft!) wird das Taschenbuch automatisch im VLB gemeldet und ist bei Thalia, Hugendubel, Lehmanns und jeder lokalen Buchhandlung (wichtig für Firmen-/Behördenbestellungen auf Rechnung!) bestellbar.

**Zweistufen-Ablauf für epubli:**
1. **DIN-A5-Innenteil bauen (`148 × 210 mm`):**
   `python scripts/build_print_docx.py --config book_config.json --format epubli_a5` + Word-PDF-Export.
   - Entfernt automatisch die KDP-ISBN und ergänzt die **zwingenden epubli-Impressumspflichten** (`Druck und Distribution im Auftrag des Autors: epubli – ein Service der neopubli GmbH, Köpenicker Straße 154a, 10997 Berlin` + `Kontaktadresse nach EU-Produktsicherheitsverordnung (GPSR): produktsicherheit@epubli.com`) sowie die eigene ladungsfähige Anschrift des Autors.
2. Bei `epubli.de` **nur Printbuch (KEIN eBook!)** anlegen (`Softcover · DIN A5 hoch · 80–90 g weiß matt · schwarz/weiß · Cover matt`), Innenteil hochladen → epubli zeigt sofort die **4er-Signatur-Seitenzahl** und die **exakten Cover-Maße in mm** (z. B. `313 × 216 mm`, `11 mm` Rücken, `3 mm` Beschnitt).
3. **WICHTIG – Barcode-Position bei epubli:** Anders als bei KDP (unten rechts!) platziert epubli den ISBN-Barcode **unten LINKS** auf der Buchrückseite! Unser Skript berücksichtigt das automatisch:
   `python scripts/build_wraparound_cover.py --config book_config.json --mode epubli_a5 --width-mm <W_MM> --height-mm <H_MM> --spine-mm <SPINE_MM>`
4. **Deutsche Buchpreisbindung beachten:** Der Bruttopreis bei epubli MUSS auf den Cent exakt identisch zum Amazon-KDP-Taschenbuchpreis sein (z. B. `19,99 €`).
5. Cover hochladen, Metadaten/Autorenprofil ergänzen, kostenlose epubli-ISBN wählen (wird bei Abschluss automatisch vergeben) und veröffentlichen.

---

## Phase 4: KDP- & epubli-Upload-Checkliste (Browser-Automation oder manuell)
- **KDP-Dateien pro Format:**
  - Taschenbuch: `<slug>_KDP_PRINT.pdf` + `<slug>_KDP_Taschenbuch_Umschlag.pdf` (Preise: Netto eingeben, z. B. `18,68 €` = `19,99 €` inkl. 7 % DE-MwSt.)
  - Hardcover: `<slug>_KDP_HARDCOVER_PRINT.pdf` + `<slug>_KDP_Hardcover_Umschlag.pdf` (mit eigener Hardcover-ISBN im Impressum!)
  - Kindle eBook: `<slug>_KINDLE.epub` + `front_cover.jpg` (Preise: Brutto, max. `9,99 €` für 70 % Tantieme auf Amazon.de)
- **Wichtig bei Browser-Uploads:** Titel/Untertitel auf Cover, Titelei und KDP-Formular müssen **zeichengetreu identisch** sein. Bei KDP-Updates die laufende Prüfung (24–72 Std.) abwarten, bevor die nächste Änderung hochgeladen wird.
- **Nach dem Livegang:** Sofort mit dem zweiten Skill **`kdp-epubli-marketing`** weitermachen (A+ Content auf alle 3 ASINs verknüpfen, Amazon Ads, KDP-Select-Entscheidung & LinkedIn-Karussell).
