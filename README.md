<p align="center">
  <img src="assets/logo.svg" alt="KDP & epubli Self-Publishing Suite Logo" width="84" height="84">
</p>

# KDP & epubli Self-Publishing Suite (`kdp-epubli-publisher`)

Ein **komplett themenneutrales Antigravity-Plugin** für deutsch- und englischsprachige Bücher (Sachbuch, Fachbuch, Ratgeber, Roman) — von der ersten Kapitelstruktur über druckfertige **Amazon-KDP-** und **epubli-Dateien** bis zum kompletten **Marketing- & Vertriebs-Setup**.

- **Für Menschen:** Klare 30-Sekunden-Installation, fertige Copy-Paste-Prompts und praxistaugliche Checklisten.
- **Für Antigravity:** Saubere Plugin-Struktur (`plugin.json`, immer-aktive Routing-Regel in `rules/AGENTS.md`, `AGENTS.md` für automatische Installation, zwei modulare `SKILL.md`-Workflows und direkt konfigurierbare Build-Skripte).

```mermaid
flowchart LR
    A["Idee, book_config.json<br/>& book_graph.json"] --> G["Buch-Abhängigkeitsgraph<br/>Blast-Radius · Sperrliste · Wortbudget"]
    G --> B["kdp-epubli-book-builder<br/>Lektorat & Build-Pipeline"]
    B --> C1["Amazon KDP<br/>Taschenbuch 6×9 · Hardcover · EPUB 3"]
    B --> C2["epubli (Buchhandel / VLB)<br/>DIN A5 Softcover · GPSR-Impressum"]
    C1 --> D["kdp-epubli-marketing<br/>A+ Content · Amazon Ads · LinkedIn"]
    C2 --> D
```

---

## Schnellstart: Installation in 30 Sekunden

### Weg 1 — Am einfachsten: Einfach Antigravity installieren lassen
Öffne ein neues Gespräch in **Antigravity** und füge genau diesen Satz ein:

> **„Installiere mir das Antigravity-Plugin aus https://github.com/Mitchel85/kdp-epubli-publisher nach `~/.gemini/config/plugins/kdp-epubli-publisher` gemäß der dortigen `AGENTS.md` und prüfe, ob alle Voraussetzungen erfüllt sind.“**

Antigravity liest automatisch die [`AGENTS.md`](AGENTS.md), klont das Plugin an die richtige Stelle, prüft Python/`pypdf` und meldet dir sofort, wenn alles startklar ist.

---

### Weg 2 — Per 1 Befehl im Terminal (mit Git)

**Windows (PowerShell):**
```powershell
git clone https://github.com/Mitchel85/kdp-epubli-publisher.git "$env:USERPROFILE\.gemini\config\plugins\kdp-epubli-publisher"
```

**macOS / Linux:**
```bash
git clone https://github.com/Mitchel85/kdp-epubli-publisher.git ~/.gemini/config/plugins/kdp-epubli-publisher
```

*(Alternativ nach dem Klonen bzw. für automatischen Systemcheck: `scripts/install.ps1` auf Windows oder `bash scripts/install.sh` auf macOS/Linux ausführen.)*

---

### Weg 3 — Ohne Git (ZIP-Download)
1. Oben rechts auf **Code → Download ZIP** klicken.
2. Den entpackten Ordner umbenennen in `kdp-epubli-publisher` und hier ablegen:
   - **Windows:** `C:\Users\<DEIN_NAME>\.gemini\config\plugins\kdp-epubli-publisher\`
   - **macOS / Linux:** `~/.gemini/config/plugins/kdp-epubli-publisher/`
3. Neues Antigravity-Gespräch öffnen — unter **Customizations → Plugins** erscheint sofort **KDP & epubli Self-Publishing Suite**.

> **Tipp (Updates einspielen):** Wenn du Weg 1 oder 2 genutzt hast, reicht für spätere Verbesserungen ein einfaches:
> `git -C ~/.gemini/config/plugins/kdp-epubli-publisher pull --ff-only`

---

## Fertige Prompts zum Loslegen

Öffne in Antigravity deinen **leeren Buchprojekt-Ordner** (nicht den Plugin-Ordner!) und starte direkt mit einem dieser Prompts:

| Ziel | Copy-Paste-Prompt für Antigravity |
|---|---|
| **Neues Buch starten** | *„Nutze `kdp-epubli-book-builder` und lege mir in diesem Ordner ein neues Buchprojekt zum Thema **[DEIN THEMA]** mit `book_config.json`, `book_graph.json` und Beispielkapiteln an.“* |
| **Roter Faden & Blast-Radius prüfen** | *„Aktualisiere meinen Buch-Abhängigkeitsgraphen (`graph_tool.py render`), prüfe alle Kapitel gegen Sperrliste, Anrede & Reihenfolge (`validate`) und zeige mir den Blast-Radius für **[KONZEPT/FIGUR/KAPITEL]** (`impact`).“* |
| **Druckdateien & eBook bauen** | *„Führe mit `kdp-epubli-book-builder` das Lektorat/Preflight durch und baue mein KDP-Taschenbuch (6×9), Hardcover, Kindle-EPUB 3 und das Wrap-Around-Cover.“* |
| **In den deutschen Buchhandel (Thalia & Co.)** | *„Erstelle mit `kdp-epubli-book-builder` zusätzlich die epubli-DIN-A5-Ausgabe inkl. korrektem GPSR-/neopubli-Impressum und epubli-Cover (Barcode links).“* |
| **Amazon A+ Content & Ads aufsetzen** | *„Nutze `kdp-epubli-marketing`: Berechne meinen Break-even-ACOS, baue alle 5 Amazon-A+-Module (`970×300` & `970×600`) und entwirf mein 3-Stufen-Amazon-Ads-Setup inkl. Negativ-Keywords.“* |
| **LinkedIn-Launch vorbereiten** | *„Erstelle mit `kdp-epubli-marketing` ein 5-seitiges 4:5-LinkedIn-PDF-Karussell zu meinem Buch inkl. Begleitpost und 1.-Kommentar-Strategie.“* |

---

## Was genau steckt im Plugin?

### 1. Skill `kdp-epubli-book-builder` — Buchbau, Abhängigkeitsgraph & Produktion
- **Buch-Abhängigkeitsgraph (`book_graph.json` + `graph_tool.py`):** Der rote Faden als Code — modelliert alle Kapitel, Leitkonzepte/Metaphern, Fallbeispiele/Romanfiguren, verbindliche Entscheidungen und eine **Altlasten-Sperrliste**. Berechnet vor jeder Änderung den **Blast-Radius** (`impact`), rendert automatisch ein visuelles **Mermaid- & Wortbudget-Cockpit** (`DEPENDENCY_GRAPH.md`) und prüft automatisiert **Sperrliste, Anrede-Konsistenz (`Sie`/`Du`/`none`) und Einführungsreihenfolge** (`INTRODUCES` vor `USES`/`EXTENDS`).
- **Single Source of Truth:** Alles entsteht aus `kapitel/*.md` + einer zentralen `book_config.json` — keine doppelte Pflege in Word.
- **Alle Zielformate aus einer Pipeline:**
  - **Amazon KDP Taschenbuch** (6 × 9 in, PDF/A ohne Lesezeichen)
  - **Amazon KDP Gebundene Ausgabe** (Hardcover Case Laminate, automatische Wrap-Maße)
  - **Amazon Kindle eBook** (valides EPUB 3 mit sauberer Typografie & Navigation)
  - **epubli Softcover** (DIN A5 für VLB / Thalia / Hugendubel / lokalen Buchhandel)
- **Gelöste Praxis-Stolpersteine:** 0 PDF-Lesezeichen (`CreateBookmarks = 0`), kein ungewollter Silbentrennungs-Bruch in Inline-Code/Dateinamen, sauber getrennte Kastentitel, exakte Buchrücken-Formeln, korrekte Barcode-Seite (KDP rechts vs. epubli links) sowie deutsche GPSR- & neopubli-Impressumspflichten.

### 2. Skill `kdp-epubli-marketing` — Marketing, Ads & Wide-Vertrieb
- **Amazon A+ Content:** 5-Modul-Bauplan (`970×300` & `970×600 px`) mit generischem HTML→PNG-Template und Realitäts-Check gegen den echten Buchinhalt.
- **Amazon Ads mit System:** Break-even-ACOS-Formel nach Format, Fokus aufs Taschenbuch, 3-Stufen-Gebotsarchitektur (Scharfschützen-Exact / Nischen-Phrase / Breit), Auto-Kampagnen-Drosselung, Negativ-Keyword-Starterliste, echter TACOS-Check und 10-Tage-Evaluations-Runbook.
- **Wide-Vertrieb:** Saubere Parallel-Strategie aus Amazon KDP + epubli (VLB) + Tolino Media, deutsche Buchpreisbindung und KDP-Select-Ausstieg (90-Tage-Frist).
- **Organischer Launch:** 4:5-LinkedIn-PDF-Karussell-Generator (5 Folien) + Rezensions-Playbook.

---

## Aufbau des Repositories (Mensch vs. Antigravity)

| Datei / Ordner | Zielgruppe | Zweck |
|---|---|---|
| [`plugin.json`](plugin.json) | **Antigravity** | Plugin-Manifest, Name, Beschreibung, Icon & Starter-Prompts |
| [`AGENTS.md`](AGENTS.md) | **Antigravity** | Maschinenlesbare Installations- & Onboarding-Anleitung beim Verlinken des Repos |
| [`rules/AGENTS.md`](rules/AGENTS.md) | **Antigravity** | Immer-aktive, kompakte Routing- & Sicherheitsregeln bei aktiviertem Plugin |
| [`skills/kdp-epubli-book-builder/`](skills/kdp-epubli-book-builder/SKILL.md) | **Antigravity + Nutzer** | Buchbau-Skill (`SKILL.md`), Format-/Impressums-Referenz & generische Build-Skripte |
| [`skills/kdp-epubli-marketing/`](skills/kdp-epubli-marketing/SKILL.md) | **Antigravity + Nutzer** | Marketing-Skill (`SKILL.md`), Ads-/Vertriebs-Playbook & A+-/Karussell-Templates |
| [`scripts/install.ps1`](scripts/install.ps1) / [`install.sh`](scripts/install.sh) | **Nutzer + Antigravity** | 1-Befehl-Installer & Updater mit integriertem Systemcheck |
| [`assets/logo.svg`](assets/logo.svg) | **Antigravity UI** | Vektor-Icon für die Plugins-Übersicht |
| [`README.md`](README.md) | **Mensch** | Diese Übersicht & Startanleitung |

---

## Technische Voraussetzungen (für lokale Build-Skripte)
- **Python 3.10+** mit `pypdf` (`pip install pypdf`)
- **Google Chrome** (oder Chromium / Microsoft Edge) im Headless-Modus für Cover-, A+- und Karussell-Rendering
- **Microsoft Word** (Windows, für den COM-PDF-Export inkl. automatischer TOC-Aktualisierung) — oder **LibreOffice Writer** auf macOS/Linux

*(Die Beratung, Konzeption, Lektorat, Buchbeschreibungen, Ads-Planung und HTML-Vorlagen funktionieren auch komplett ohne Word.)*

---

## Kompatibilität & Datenschutz
- **Andere Agenten:** Die beiden Ordner unter `skills/` folgen dem offenen `SKILL.md`-Standard und lassen sich 1:1 auch in **Claude Code** (`.claude/skills/`), **Cursor**, **Codex** oder **Hermes** (`~/.hermes/skills/`) nutzen.
- **Projekt-lokale Nutzung:** Wer das Plugin nur für ein einzelnes Buch aktivieren möchte, kopiert einfach die beiden Unterordner aus `skills/` nach `<dein-buchprojekt>/.agents/skills/`.
- **100 % themenneutral & sauber:** Dieses Repository enthält keinerlei persönliche Daten, fremde Buchinhalte, echte ISBNs/ASINs oder feste Benutzerpfade. Alle Buchdaten liegen ausschließlich lokal in der eigenen `book_config.json` des Nutzers.

---

## Lizenz
[MIT License](LICENSE)
