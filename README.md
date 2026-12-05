# KDP & epubli Self-Publishing Suite (`kdp-epubli-publisher`)

Ein **komplett themenneutrales** Antigravity-Plugin mit zwei eng verzahnten Skills und direkt lauffähigen, konfigurierbaren Build-Skripten für deutsch- und englischsprachige Bücher (Sachbuch, Fachbuch, Ratgeber, Roman).

## Was ist enthalten?

1. **Skill `kdp-epubli-book-builder` (Buchbau & Produktion)**
   - End-to-End-Workflow: Konzept & Kapitelstruktur → Markdown-Manuskript → Lektorat & Preflight → **KDP Taschenbuch (6 × 9 in)**, **KDP Hardcover (Case Laminate)**, **Kindle eBook (EPUB 3)** und **epubli Softcover (DIN A5, VLB / Thalia / Buchhandel)**.
   - Fertige, über `book_config.json` gesteuerte Python- & PowerShell-Skripte (ohne feste Pfade, ohne fest verdrahtete Buchinhalte).
   - Alle technischen Stolpersteine aus der Praxis bereits gelöst: 0 PDF-Lesezeichen (`no bookmarks`), kein Silbentrennungs-Bruch in Inline-Code/Dateinamen, sauber getrennte Kastentitel, Hurenkinder-Schutz, exakte Buchrücken- & Wrap-Formeln, GPSR- & neopubli-Impressumspflichten.

2. **Skill `kdp-epubli-marketing` (Marketing, A+ Content, Amazon Ads & Wide-Vertrieb)**
   - **Amazon A+ Content:** 5-Modul-Bauplan (`970×300` & `970×600 px`) inkl. HTML→PNG-Generator, Klartext-Regeln und Check gegen Buchinhalt (keine Falschversprechen!).
   - **Amazon Ads:** Break-even-ACOS-Formel nach Format (eBook vs. Taschenbuch vs. Hardcover), warum man i. d. R. nur das Taschenbuch bewirbt, 3-Stufen-Gebotsarchitektur (Scharfschützen-Exact / Nischen-Phrase / Breit), Auto-Drosselung gegen Produktseiten-Streuverlust, Negative-Keyword-Starterliste, echter TACOS-Check und 10-Tage-Evaluations-Runbook.
   - **Wide-Vertrieb (Thalia, Hugendubel, lokaler Buchhandel):** Paralleles Setup aus Amazon KDP + epubli (VLB) + Tolino Media, deutsche Buchpreisbindung und KDP-Select-Ausstieg (90-Tage-Frist).
   - **Organischer Launch-Funnel:** 4:5-LinkedIn-PDF-Karussell-Generator (5 Folien), 1.-Kommentar-Strategie und sauberer Rezensionsaufbau.

---

## Installation in 3 Schritten (Antigravity)

1. **Repository klonen oder ZIP entpacken** in deinen Antigravity-Plugin-Ordner:
   - **Windows (PowerShell):**
     ```powershell
     git clone https://github.com/Mitchel85/kdp-epubli-publisher.git "$env:USERPROFILE\.gemini\config\plugins\kdp-epubli-publisher"
     ```
   - **macOS / Linux:**
     ```bash
     git clone https://github.com/Mitchel85/kdp-epubli-publisher.git ~/.gemini/config/plugins/kdp-epubli-publisher
     ```
   - **Ohne Git (ZIP):** Auf GitHub oben auf **Code → Download ZIP** klicken und den Inhalt in `C:\Users\<DEIN_NAME>\.gemini\config\plugins\kdp-epubli-publisher\` (bzw. `~/.gemini/config/plugins/kdp-epubli-publisher/`) entpacken.
   *(Alternativ nur für ein einzelnes Buchprojekt: die beiden Ordner aus `skills/` in `<dein-buchprojekt>/.agents/skills/` kopieren.)*
2. **Antigravity öffnen** (ggf. neues Gespräch starten – unter *Customizations / Plugins* erscheint **KDP & epubli Self-Publishing Suite**).
3. **Loslegen** mit einem Prompt wie:
   > *„Nutze den Skill kdp-epubli-book-builder und lege mir in diesem Ordner ein neues Buchprojekt mit `book_config.json` und Beispielkapiteln an.“*

*(Hinweis für Claude Code / Cursor / Codex / Hermes: Die beiden Ordner unter `skills/` folgen dem offenen `SKILL.md`-Standard und können 1:1 in `.claude/skills/` bzw. `~/.hermes/skills/` kopiert werden.)*

---

## Technische Voraussetzungen für die lokalen Build-Skripte
- **Python 3.10+** mit `pypdf` (`pip install pypdf`)
- **Google Chrome** (oder Chromium/Edge) im Headless-Modus für pixelgenaue Cover-, A+- und Karussell-PDFs/PNGs
- **Microsoft Word** (Windows, für den COM-PDF-Export inkl. automatischer TOC-Aktualisierung) – alternativ LibreOffice Writer auf macOS/Linux
