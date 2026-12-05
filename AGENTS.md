# Agent Guide (`kdp-epubli-publisher`)

Diese Datei richtet sich direkt an **Antigravity** (und andere Coding-Agents wie Claude Code, Cursor, Codex oder Hermes), wenn ein Nutzer dieses Repository verlinkt, öffnet oder installieren lässt.

## 1. Zweck dieses Repositories
Dieses Repository ist ein **fertiges, themenneutrales Antigravity-Plugin** (`plugin.json` im Root) mit:
- `skills/kdp-epubli-book-builder/` — End-to-End Buchbau & Produktion (Markdown → KDP 6×9 Taschenbuch, KDP Hardcover, Kindle EPUB 3, epubli DIN A5 Softcover inkl. Cover & Preflight)
- `skills/kdp-epubli-marketing/` — Amazon A+ Content (5 Module), Amazon Ads (3-Stufen-Setup, Break-even-ACOS, TACOS, 10-Tage-Evaluation), Wide-Vertrieb (epubli/VLB/Tolino) & LinkedIn-PDF-Karussell
- `rules/AGENTS.md` — automatische Routing- und Sicherheitsregeln bei aktiviertem Plugin
- `assets/logo.svg` — Plugin-Icon für die Antigravity-UI

## 2. Automatisierte Installation für Antigravity
Wenn der Nutzer dich bittet, dieses Repository als Antigravity-Plugin zu installieren oder zu aktualisieren:

1. **Zielverzeichnis bestimmen:**
   - Windows: `%USERPROFILE%\.gemini\config\plugins\kdp-epubli-publisher`
   - macOS / Linux: `~/.gemini/config/plugins/kdp-epubli-publisher`
2. **Klonen oder aktualisieren:**
   - Falls das Zielverzeichnis noch nicht existiert:
     `git clone https://github.com/Mitchel85/kdp-epubli-publisher.git "<ZIELVERZEICHNIS>"`
   - Falls es bereits ein Git-Repo ist:
     `git -C "<ZIELVERZEICHNIS>" pull --ff-only`
   - Alternativ `scripts/install.ps1` (Windows) bzw. `scripts/install.sh` (macOS/Linux) ausführen.
3. **Integrität prüfen:**
   - Sicherstellen, dass `plugin.json`, `rules/AGENTS.md`, `skills/kdp-epubli-book-builder/SKILL.md` und `skills/kdp-epubli-marketing/SKILL.md` im Zielverzeichnis vorhanden sind.
4. **Systemvoraussetzungen für lokale Builds prüfen (nur melden, nicht ungefragt installieren):**
   - `python --version` (3.10+) und `python -c "import pypdf"` (für PDF-Seitenzahl/Preflight)
   - Browser für Headless-PDF/PNG-Rendering (Google Chrome, Chromium oder Microsoft Edge)
   - Microsoft Word (Windows COM-Export) oder LibreOffice Writer (macOS/Linux)
5. **Abschlussmeldung an den Nutzer:**
   - Bestätige die erfolgreiche Installation, nenne den Installationspfad und biete direkt an, entweder ein neues Buchprojekt anzulegen (`kdp-epubli-book-builder`) oder ein bestehendes Buch zu vermarkten (`kdp-epubli-marketing`).

## 3. Arbeitsweise im Buchprojekt des Nutzers
- **Niemals Dateien innerhalb des Plugin-Ordners mit Buchinhalten des Nutzers überschreiben.** Alle Buchdateien (`book_config.json`, `kapitel/`, `abbildungen/`, `cover/`, `build/`) gehören in den eigenen Projektordner des Nutzers.
- Vor der Ausführung einzelner Schritte immer die zugehörige `SKILL.md` und die jeweilige Datei unter `references/` lesen.
