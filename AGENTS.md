# Universal Agent Guide (`kdp-epubli-publisher`)

Diese Anweisung richtet sich **generisch an jeden KI-Coding- oder Schreib-Agenten** (**Antigravity**, **Claude Code**, **Cursor**, **Codex**, **Windsurf**, **Hermes**, **Gemini CLI** usw.), wenn ein Nutzer dieses Repository verlinkt, öffnet oder installieren lässt.

---

## 1. Was dieses Repository enthält
Ein **themenneutrales Self-Publishing-Paket** nach dem offenen `SKILL.md`-Standard (+ natives Antigravity-Plugin via `plugin.json`):
- `skills/kdp-epubli-book-builder/` — Buchkonzept, **Buch-Abhängigkeitsgraph** (`book_graph.example.json` + `graph_tool.py`), Markdown-Manuskript, Lektorat/Preflight, **Amazon KDP** (Taschenbuch 6×9, Hardcover, Kindle EPUB 3) und **epubli** (DIN A5 Softcover für VLB / Buchhandel).
- `skills/kdp-epubli-marketing/` — **Objektive Keyword-Recherche** (`keyword_research.py`), **Amazon A+ Content** (5 Module + 100-Zeichen Alt-Text-SEO), **Profi-Amazon-Ads** (`rpc_optimizer_cli.py`, SKC + Placement-Multiplier, Staubsauger, 4-Wege-Auto, Category Sniper, Defensiver Burggraben, Also-Bought, Bid-Down & TACoS), **Wide-Vertrieb** (epubli / VLB / Tolino / Buchpreisbindung) & **LinkedIn-4:5-PDF-Karussell**.
- `rules/AGENTS.md` — kompakte, immer-aktive Routing- und Sicherheitsregeln für Antigravity-Plugins.
- `scripts/install.ps1` / `scripts/install.sh` — 1-Befehl-Installer & Updater inkl. Systemcheck.

---

## 2. Automatisierte Installation (je nach Agent)
Wenn der Nutzer dich bittet, dieses Repository zu installieren oder einzubinden, wähle den passenden Zielpfad deiner Umgebung:

| KI-Agent / Umgebung | Zielpfad | Was kopieren / klonen? |
|---|---|---|
| **Antigravity (empfohlen: komplettes Plugin)** | `~/.gemini/config/plugins/kdp-epubli-publisher` *(Windows: `%USERPROFILE%\.gemini\config\plugins\kdp-epubli-publisher`)* | Gesamtes Repository klonen (oder `scripts/install.ps1` / `scripts/install.sh` ausführen) |
| **Claude Code** | `~/.claude/skills/` *(oder `<projekt>/.claude/skills/`)* | Die beiden Ordner `kdp-epubli-book-builder/` und `kdp-epubli-marketing/` aus `skills/` |
| **Hermes Agent** | `~/.hermes/skills/` | Die beiden Ordner aus `skills/` |
| **Cursor / Codex / Windsurf / Projekt-lokal** | `<buchprojekt>/.agents/skills/` *(bzw. agent-spezifischer Skills-Ordner)* | Die beiden Ordner aus `skills/` + optional diese `AGENTS.md` referenzieren |
| **Ohne Installation (direkt aus dem Repo)** | Beliebiger lokaler Clone | Direkt `skills/<skill>/SKILL.md`, `references/*` und `scripts/*` lesen & ausführen |

### Installations- & Prüf-Checkliste für Agenten
1. **Installieren oder aktualisieren:**
   - Neu: `git clone https://github.com/Mitchel85/kdp-epubli-publisher.git "<ZIEL>"`
   - Update: `git -C "<ZIEL>" pull --ff-only`
2. **Integrität prüfen:** Existieren `plugin.json`, `skills/kdp-epubli-book-builder/SKILL.md`, `skills/kdp-epubli-book-builder/scripts/graph_tool.py` und `skills/kdp-epubli-marketing/SKILL.md`?
3. **Systemvoraussetzungen für lokale Builds prüfen (nur melden, nicht ungefragt installieren):**
   - `python --version` (3.10+) und `python -c "import pypdf"` (für PDF-Preflight & Cover-Prüfung)
   - Headless-Browser (Google Chrome, Chromium oder Microsoft Edge) für Cover-, A+- und Karussell-Rendering
   - Microsoft Word (Windows COM-Export) oder LibreOffice Writer (macOS/Linux)
4. **Bestätigung an den Nutzer:** Installationspfad melden und direkt fragen, ob ein neues Buchprojekt gestartet (`kdp-epubli-book-builder`) oder ein bestehendes Buch vermarktet (`kdp-epubli-marketing`) werden soll.

---

## 3. Verbindliches Arbeitsprotokoll (generisch für jeden KI-Agenten)

Wenn du den Nutzer bei einem konkreten Buchprojekt begleitest, halte dich strikt an diese 6 Regeln:

1. **Saubere Trennung:** Niemals Dateien innerhalb dieses Plugin-/Skill-Repositories mit Inhalten des Nutzers überschreiben. Alle Projektdateien (`book_config.json`, `book_graph.json`, `DEPENDENCY_GRAPH.md`, `kapitel/`, `abbildungen/`, `cover/`, `build/`) gehören ausschließlich in den **Projektordner des Nutzers**.
2. **Skill-Routing:**
   - Buchbau, Struktur, Schreiben, Lektorat, Druck-PDF, Cover, EPUB, KDP-/epubli-Upload → **zuerst `skills/kdp-epubli-book-builder/SKILL.md` + `references/formats_and_impressum.md` lesen**.
   - Produktseite, A+ Content, Amazon Ads, KDP Select vs. Wide/VLB, LinkedIn-Launch → **zuerst `skills/kdp-epubli-marketing/SKILL.md` + `references/ads_and_distribution_playbook.md` lesen**.
3. **Dependency-Graph-First (Roter Faden als Code):**
   - Lege in jedem neuen Buchprojekt neben `book_config.json` sofort eine **`book_graph.json`** (Vorlage: `skills/kdp-epubli-book-builder/scripts/book_graph.example.json`) an.
   - **Vor jeder größeren Änderung** an Konzepten, Beispielen, Figuren, Zahlen oder Kapiteln: `python graph_tool.py impact <NODE_ID> --graph book_graph.json` ausführen und alle betroffenen Kapitel im Blast-Radius mitziehen.
   - **Nach jedem neuen/geänderten Kapitel:** `python graph_tool.py render --graph book_graph.json` ausführen (aktualisiert `DEPENDENCY_GRAPH.md` + Wortbudget).
   - **Vor jedem Druck-/EPUB-Build:** `python graph_tool.py validate --graph book_graph.json` muss `0` Regelverstöße liefern (Sperrliste, Anrede-Konsistenz, Einführungsreihenfolge).
4. **Keine Daten erfinden:** Niemals Autorennamen, Adressen, E-Mails, ISBNs, ASINs, Preise oder Impressumsangaben raten — immer aus `book_config.json` lesen oder gezielt beim Nutzer erfragen.
5. **Mitgelieferte Skripte nutzen:** Vor dem Neuschreiben eigener Konverter immer die fertigen, konfigurierbaren Vorlagen in `skills/*/scripts/` verwenden.
6. **Harte technische Guardrails:**
   - Druck-PDFs immer **ohne Lesezeichen** (`CreateBookmarks = 0`) exportieren, pro Buch **einen festen PDF-Renderer pinnen** (Word Windows *oder* LibreOffice macOS/Linux — verschiedene Renderer ändern Zeilenumbruch & Seitenzahl) und das KDP-Cover direkt per `--pdf <druck.pdf>` aus der finalen PDF bauen.
   - Barcode-Seite nie verwechseln: **Amazon KDP = rechts unten**, **epubli = links unten** (+ GPSR- & neopubli-Impressumspflichten bei epubli).
   - **10-%-Leseprobe:** Impressum & Vita ans Buchende legen, damit mobile Käufer sofort beim Inhalt starten.
   - **Amazon Ads:** Vor dem Start **Break-even-ACOS & Max-CPC** (`rpc_optimizer_cli.py`) berechnen, Werbekeywords mit den **7 KDP-Backend-Keywords** synchronisieren (`keyword_research.py`), **niemals** *Erhöhen & senken* + Top-of-Search-Boost stapeln und automatische Event-/Weihnachts-Gebotsregeln abwählen.
