<p align="center">
  <img src="assets/logo.svg" alt="KDP & epubli Self-Publishing Suite Logo" width="84" height="84">
</p>

# KDP & epubli Self-Publishing Suite (`kdp-epubli-publisher`)

[![CI](https://github.com/Mitchel85/kdp-epubli-publisher/actions/workflows/ci.yml/badge.svg)](https://github.com/Mitchel85/kdp-epubli-publisher/actions/workflows/ci.yml)
[![Release](https://img.shields.io/github/v/release/Mitchel85/kdp-epubli-publisher?color=14b8a6)](https://github.com/Mitchel85/kdp-epubli-publisher/releases/latest)
[![License: MIT](https://img.shields.io/badge/License-MIT-38bdf8.svg)](LICENSE)

Ein **komplett themenneutrales Skill- & Plugin-Paket** für **Antigravity** und andere KI-Agenten (**Claude Code, Cursor, Codex, Windsurf, Hermes, Gemini CLI**) — für deutsch- und englischsprachige Bücher (Sachbuch, Fachbuch, Ratgeber, Roman). Es deckt den kompletten Lebenszyklus ab: vom **Buch-Abhängigkeitsgraphen** über druckfertige **Amazon-KDP-** und **epubli-Dateien** bis zu **A+ Content, Amazon Ads, Buchhandel (VLB) & LinkedIn-Launch**.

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

## EAM-Vibes :-): Der Buch-Abhängigkeitsgraph (Roter Faden als Code)

Das größte Problem beim Schreiben langer Bücher mit KI ist nicht der erste Entwurf — sondern die **Konsistenz über 150–300 Seiten**: Figuren oder Fallbeispiele widersprechen sich plötzlich, Konzepte werden doppelt erklärt, gestrichene Arbeitstitel tauchen in Kapitel 7 wieder auf oder die Anrede springt von „Sie“ auf „Du“.

Dieses Paket löst genau das mit einer maschinenlesbaren **`book_graph.json`** + **`graph_tool.py`**:

| Problem beim Schreiben ohne Graph | Lösung mit `book_graph.json` + `graph_tool.py` |
|---|---|
| *„Wo überall wirkt sich eine Änderung an Figur/Beispiel X aus?“* | **`impact <NODE_ID>`** berechnet sofort den mehrstufigen **Blast-Radius** über alle betroffenen Kapitel (aufwärts & abwärts). |
| *„Wurde ein Konzept genutzt, bevor es erklärt wurde?“* | **`validate`** prüft automatisch die **Einführungsreihenfolge** (`INTRODUCES` immer vor `USES`/`EXTENDS`). |
| *„Sind alte Namen, Arbeitstitel oder `TODO`s übrig geblieben?“* | **`validate`** scannt alle Kapitel gegen deine **Altlasten-Sperrliste** (`discarded.forbidden_terms`). |
| *„Rutscht irgendwo ein versehentliches ‚Du‘ ins ‚Sie‘-Buch?“* | **`validate`** prüft die **Anrede-Konsistenz** (`Sie`, `Du` oder `none` für Romane — Codeblöcke automatisch ignoriert). |
| *„Wie liegen wir beim Umfang und roten Faden?“* | **`render`** erzeugt automatisch `DEPENDENCY_GRAPH.md` mit farbkodiertem **Mermaid-Graphen** & **Ist-vs.-Ziel-Wortbudget-Matrix**. |

```mermaid
flowchart LR
    C0["CHAP_00: Einleitung"] -->|INTRODUCES| M["Leitkonzept / Metapher"]
    C0 -->|INTRODUCES| F["Fallbeispiel / Hauptfigur"]
    C1["CHAP_01: Grundlagen"] -->|USES| M
    C1 -->|INTRODUCES| A["Checkliste / Artefakt"]
    C2["CHAP_02: Praxis"] -->|EXTENDS| F
    C2 -->|EXTENDS| A
```

> **Funktioniert für jedes Genre:** Im Sach-/Fachbuch steuert der Graph Konzepte, Fallbeispiele, Kennzahlen und Werkzeuge — im Roman Figuren, Motive, Schauplätze und Handlungsstränge.
> **Live-Beispiel direkt hier im Repo:** Schau dir das automatisch erzeugte Cockpit im [Mini-Beispielbuch (`examples/mini-buch/DEPENDENCY_GRAPH.md`)](examples/mini-buch/DEPENDENCY_GRAPH.md) an!

---

## Schnellstart: Installation für Antigravity & beliebige KI-Agenten

### Weg 1 — Am einfachsten: Einfach deinen KI-Agenten machen lassen

**Für Antigravity** (kopiere diesen einen Satz in ein neues Gespräch):
> **„Installiere mir das Antigravity-Plugin aus https://github.com/Mitchel85/kdp-epubli-publisher nach `~/.gemini/config/plugins/kdp-epubli-publisher` gemäß der dortigen `AGENTS.md` und prüfe, ob alle Voraussetzungen erfüllt sind.“**

**Generisch für jeden anderen KI-Agenten** (Claude Code, Cursor, Codex, Windsurf, Hermes, Gemini CLI):
> **„Lies `https://github.com/Mitchel85/kdp-epubli-publisher/blob/main/AGENTS.md`, installiere die beiden Skills aus `skills/` in das passende Skill-Verzeichnis deiner Umgebung, prüfe die Systemvoraussetzungen und halte dich bei meinem Buchprojekt strikt an das Arbeitsprotokoll in `AGENTS.md`.“**

Die [`AGENTS.md`](AGENTS.md) im Root enthält eine komplette, generische Installations- und Arbeitsanweisung für alle gängigen Agenten.

---

### Weg 2 — Per 1 Befehl im Terminal (mit Git)

**Windows (PowerShell — Antigravity):**
```powershell
git clone https://github.com/Mitchel85/kdp-epubli-publisher.git "$env:USERPROFILE\.gemini\config\plugins\kdp-epubli-publisher"
```

**macOS / Linux (Antigravity):**
```bash
git clone https://github.com/Mitchel85/kdp-epubli-publisher.git ~/.gemini/config/plugins/kdp-epubli-publisher
```

*(Optional mit automatischem Systemcheck: `scripts/install.ps1` auf Windows oder `bash scripts/install.sh` auf macOS/Linux ausführen.)*

**Zielpfade für andere Agenten (offener `SKILL.md`-Standard):**

| Agent / Einsatz | Zielpfad | Was dorthin gehört |
|---|---|---|
| **Antigravity (Plugin)** | `~/.gemini/config/plugins/kdp-epubli-publisher/` | Komplettes Repo |
| **Claude Code** | `~/.claude/skills/` *(oder `<projekt>/.claude/skills/`)* | Beide Ordner aus `skills/` |
| **Hermes Agent** | `~/.hermes/skills/` | Beide Ordner aus `skills/` |
| **Cursor / Codex / Windsurf / Projekt-lokal** | `<buchprojekt>/.agents/skills/` | Beide Ordner aus `skills/` |

---

### Weg 3 — Ohne Git (1-Klick-ZIP aus Releases)
1. Lade unter **[Releases → `kdp-epubli-publisher.zip`](https://github.com/Mitchel85/kdp-epubli-publisher/releases/latest)** das fertige Archiv herunter *(enthält bereits den exakt richtig benannten Ordner `kdp-epubli-publisher/` — kein Umbenennen nötig!)*.
2. Direkt in deinen Plugin-Ordner entpacken:
   - **Windows:** `C:\Users\<DEIN_NAME>\.gemini\config\plugins\` → ergibt `...\plugins\kdp-epubli-publisher\`
   - **macOS / Linux:** `~/.gemini/config/plugins/` → ergibt `~/.gemini/config/plugins/kdp-epubli-publisher/`
3. Neues Antigravity-Gespräch öffnen — unter **Customizations → Plugins** erscheint sofort **KDP & epubli Self-Publishing Suite**.

> **Tipp (Updates einspielen):** Mit Git reicht später ein einziger Befehl:
> `git -C ~/.gemini/config/plugins/kdp-epubli-publisher pull --ff-only`

---

## Fertige Prompts zum Loslegen

Öffne deinen **leeren Buchprojekt-Ordner** (nicht den Plugin-Ordner!) und starte direkt mit einem dieser Prompts:

| Ziel | Copy-Paste-Prompt für deinen KI-Agenten |
|---|---|
| **Neues Buch starten** | *„Nutze `kdp-epubli-book-builder` und lege mir in diesem Ordner ein neues Buchprojekt zum Thema **[DEIN THEMA]** mit `book_config.json`, `book_graph.json` und Beispielkapiteln an.“* |
| **Roter Faden & Blast-Radius prüfen** | *„Aktualisiere meinen Buch-Abhängigkeitsgraphen (`graph_tool.py render`), prüfe alle Kapitel gegen Sperrliste, Anrede & Reihenfolge (`validate`) und zeige mir den Blast-Radius für **[KONZEPT/FIGUR/KAPITEL]** (`impact`).“* |
| **Druckdateien & eBook bauen** | *„Führe mit `kdp-epubli-book-builder` das Lektorat/Preflight durch und baue mein KDP-Taschenbuch (6×9), Hardcover, Kindle-EPUB 3 und das Wrap-Around-Cover.“* |
| **In den deutschen Buchhandel (Thalia & Co.)** | *„Erstelle mit `kdp-epubli-book-builder` zusätzlich die epubli-DIN-A5-Ausgabe inkl. korrektem GPSR-/neopubli-Impressum und epubli-Cover (Barcode links).“* |
| **Objektive Keyword- & Backend-Analyse** | *„Starte `keyword_research.py` für meine Kernthemen (DE/US), finde echte Amazon-Bücher-Suchbegriffe + Autocomplete-Störwörter und baue meine 7 KDP-Backend-Keywords synchron dazu.“* |
| **Amazon A+ Content & Profi-Ads aufsetzen** | *„Nutze `kdp-epubli-marketing`: Rechne meinen Break-even-ACOS & Max-CPC (`rpc_optimizer_cli.py`), baue 5 Amazon-A+-Module inkl. 100-Zeichen-Alt-Texten und entwirf mein Profi-Ads-Portfolio (SKC + Placement-Multiplier, 0,10-€-Staubsauger, Category Sniper, Defensiver Burggraben, Also-Bought-ASINs).“* |
| **LinkedIn-Launch vorbereiten** | *„Erstelle mit `kdp-epubli-marketing` ein 5-seitiges 4:5-LinkedIn-PDF-Karussell zu meinem Buch inkl. Begleitpost und 1.-Kommentar-Strategie.“* |

---

## Was genau steckt in den beiden Skills?

### 1. Skill `kdp-epubli-book-builder` — Buchbau, Abhängigkeitsgraph & Produktion
- **Buch-Abhängigkeitsgraph (`book_graph.json` + `graph_tool.py`):** Roter Faden, Blast-Radius-Analyse (`impact`), Mermaid- & Wortbudget-Cockpit (`render`) sowie automatische Konsistenzprüfung (`validate`).
- **Single Source of Truth:** Alles entsteht aus `kapitel/*.md` + `book_config.json` — keine doppelte Pflege in Word.
- **Alle 4 Zielformate aus einer Pipeline:**
  - **Amazon KDP Taschenbuch** (6 × 9 in, PDF/A ohne Lesezeichen)
  - **Amazon KDP Gebundene Ausgabe** (Hardcover Case Laminate, automatische Wrap-Maße)
  - **Amazon Kindle eBook** (valides EPUB 3 mit sauberer Typografie & Navigation)
  - **epubli Softcover** (DIN A5 für VLB / Thalia / Hugendubel / lokalen Buchhandel)
- **Gelöste Praxis-Stolpersteine:** 0 PDF-Lesezeichen (`CreateBookmarks = 0`), **10-%-Leseproben-Engineering** (Impressum & Vita ans Buchende), Renderer-Pinning + direktes `--pdf`-Auslesen für Cover, kein Silbentrennungs-Bruch in Inline-Code/Dateinamen, korrekte Barcode-Seite (KDP rechts vs. epubli links) sowie deutsche GPSR- & neopubli-Impressumspflichten.

### 2. Skill `kdp-epubli-marketing` — Objektive Keywords, Profi-Ads & Wide-Vertrieb
- **Objektive Keyword- & Backend-Hygiene (`keyword_research.py`):** Fragt kostenlos echte Amazon-Bücher-Suchvorschläge (`stripbooks`, DE & US) + Google Suggest ab, erkennt Autocomplete-Fallen für Negative Keywords und synchronisiert Ads-Keywords mit den **7 KDP-Backend-Keywords**.
- **Amazon A+ Content + 100-Zeichen Alt-Text-SEO:** 5-Modul-Bauplan (`970×300` & `970×600 px`), Realitäts-Check gegen das Buch und gezieltes 100-Zeichen-Alt-Text-Hacking pro Bild.
- **Profi-Amazon-Ads-Architektur (`rpc_optimizer_cli.py`):**
  - **Single Keyword Campaigns (SKC) + Placement-Multiplier-Hacking** (`0,14–0,18 €` Basis + `+250–350 %` Top-of-Search bei *Nur senken*)
  - **0,10-€-Staubsauger (Catch-All)** für alle Buchformate, **4-Wege-Auto-Spaltung**, **Category-Refinement-Sniper** (`Preis ≥ eigen` & `0–3 ★`), **Defensiver ASIN-Burggraben** (Format-Upsell & Schutz) & **Also-Bought-Infiltration**
  - **Deterministische RPC-Mathematik:** $\text{Max-CPC} = \text{Tantieme} \times \text{CVR}$, **-25-%-Bid-Down statt Reflex-Negativ**, **TACoS-Steuerung** & Schutz vor der *Up-and-Down*-Falle und automatischen Event-/Weihnachts-Gebotsregeln!
- **Wide-Vertrieb & Externer Traffic:** Parallele Strategie aus Amazon KDP + epubli (VLB) + Tolino Media, Buchpreisbindung, KDP-Select-Ausstieg (Tag 90), Canonical-URLs / Search-Find-Buy & 4:5-LinkedIn-PDF-Karussell-Generator.

---

## Aufbau des Repositories (Mensch vs. KI-Agent)

| Datei / Ordner | Zielgruppe | Zweck |
|---|---|---|
| [`AGENTS.md`](AGENTS.md) | **Alle KI-Agenten** | Generische Installations-, Routing- & Arbeitsanweisung (Antigravity, Claude Code, Cursor, Codex, Hermes usw.) |
| [`plugin.json`](plugin.json) | **Antigravity** | Plugin-Manifest, Name, Beschreibung, Icon & Starter-Prompts |
| [`rules/AGENTS.md`](rules/AGENTS.md) | **Antigravity** | Immer-aktive, kompakte Routing- & Sicherheitsregeln bei aktiviertem Plugin |
| [`skills/kdp-epubli-book-builder/`](skills/kdp-epubli-book-builder/SKILL.md) | **KI-Agent + Nutzer** | Buchbau-Skill (`SKILL.md`), Format-/Impressums-Referenz, `graph_tool.py` & Build-Skripte |
| [`skills/kdp-epubli-marketing/`](skills/kdp-epubli-marketing/SKILL.md) | **KI-Agent + Nutzer** | Marketing-Skill (`SKILL.md`), Ads-/Vertriebs-Playbook & A+-/Karussell-Templates |
| [`scripts/install.ps1`](scripts/install.ps1) / [`install.sh`](scripts/install.sh) | **Nutzer + KI-Agent** | 1-Befehl-Installer & Updater mit integriertem Systemcheck |
| [`examples/mini-buch/`](examples/mini-buch/README.md) | **Nutzer + CI** | Lauffähiges 3-Kapitel-Demobuch zum sofortigen Testen (`graph_tool.py`, DOCX & EPUB 3) |
| [`assets/logo.svg`](assets/logo.svg) | **Antigravity UI** | Vektor-Icon für die Plugins-Übersicht |
| [`README.md`](README.md) | **Mensch** | Diese Übersicht & Startanleitung |

---

## Technische Voraussetzungen (für lokale Build-Skripte)
- **Python 3.10+** mit `pypdf` (`pip install pypdf`)
- **Google Chrome** (oder Chromium / Microsoft Edge) im Headless-Modus für Cover-, A+- und Karussell-Rendering
- **Microsoft Word** (Windows, für den COM-PDF-Export inkl. automatischer TOC-Aktualisierung) — oder **LibreOffice Writer** auf macOS/Linux

*(Konzeption, Abhängigkeitsgraph, Lektorat, Buchbeschreibungen, Ads-Planung und HTML-Vorlagen funktionieren komplett plattformunabhängig — auch ohne Word.)*

---

## Datenschutz, Marken & Lizenz
- **100 % themenneutral & sauber:** Alle Skills, Vorlagen und Skripte sind frei von fremden Buchinhalten, echten ISBNs/ASINs oder festen Benutzerpfaden. Alle Buchdaten liegen ausschließlich lokal im eigenen Projektordner des Nutzers.
- **Lizenz:** [MIT License](LICENSE)

> **Marken- & Unabhängigkeitshinweis:** Dieses Projekt ist ein unabhängiges Open-Source-Werkzeug und steht in keiner Verbindung zu Amazon.com, Inc. (Kindle Direct Publishing / KDP) oder der neopubli GmbH (epubli); es wird von dort weder gesponsert noch unterstützt. *Amazon®*, *Kindle®*, *KDP®* und *epubli®* sind eingetragene Marken der jeweiligen Rechteinhaber und dienen ausschließlich der Beschreibung der unterstützten Zielformate und Publishing-Workflows.

---

<sub>Wenn dir das Plugin Zeit spart oder bei deinem Buchprojekt hilft, freue ich mich über einen kleinen Kaffee:</sub><br>
[![Einen Kaffee spenden](https://img.shields.io/badge/Einen%20Kaffee%20spenden-PayPal-00457C?style=flat-square&logo=paypal&logoColor=white)](https://www.paypal.com/donate/?business=michaestel%40gmail.com&no_recurring=0&currency_code=EUR)
