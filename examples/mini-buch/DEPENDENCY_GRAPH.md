# Buch-Abhängigkeitsgraph & Steuerungs-Cockpit: „Kaffee perfekt brühen“

**Untertitel:** *Der kompakte Praxis-Leitfaden für klaren Geschmack ohne Profi-Maschine*  
**Anrede:** `Sie (klar, direkt, praxisnah)`  
**Version:** `1.0.0` | **Stand:** `2026-12-05` | **Ziel-Wortbudget:** `320` Wörter

---

## 1. Visueller Abhängigkeitsgraph (Mermaid)

```mermaid
flowchart TD
  classDef chapter fill:#1e293b,stroke:#38bdf8,color:#f8fafc,stroke-width:2px;
  classDef metaphor fill:#3b0764,stroke:#c084fc,color:#faf5ff,stroke-width:2px;
  classDef case fill:#064e3b,stroke:#34d399,color:#ecfdf5,stroke-width:2px;
  classDef artifact fill:#7c2d12,stroke:#fb923c,color:#fff7ed,stroke-width:2px;
  CHAP_00["Einleitung: Warum guter Kaffee kein Zufall ist"]:::chapter
  CHAP_01["Kapitel 1: Bohne, Mahlgrad und Wasser"]:::chapter
  CHAP_02["Kapitel 2: Schritt-für-Schritt-Brührezept & Fehlerdiagnose"]:::chapter
  META_EXTRAKTION["Goldene Extraktionsregel (Sauer → Süß → Bitter)"]:::metaphor
  CASE_HANDFILTER["Durchgehendes Beispiel: 500 ml Handfilter am Morgen"]:::case
  ART_60G_REGEL["60-Gramm-Faustregel & Brüh-Checkliste"]:::artifact
  CHAP_00 -->|"INTRODUCES"| META_EXTRAKTION
  CHAP_00 -->|"INTRODUCES"| CASE_HANDFILTER
  CHAP_01 -->|"USES"| META_EXTRAKTION
  CHAP_01 -->|"INTRODUCES"| ART_60G_REGEL
  CHAP_02 -->|"EXTENDS"| CASE_HANDFILTER
  CHAP_02 -->|"EXTENDS"| ART_60G_REGEL
  CHAP_02 -->|"USES"| META_EXTRAKTION
  CHAP_02 -->|"DEPENDS_ON"| CHAP_01
```

---

## 2. Kapitelplan, Wortbudget & Abhängigkeits-Matrix

| ID | Kapitel | Teil | Ziel-Wörter | Ist-Wörter | Status | Führt ein (`INTRODUCES`) | Nutzt / Erweitert (`USES` / `EXTENDS` / `DEPENDS_ON`) |
|---|---|---|---:|---:|---|---|---|
| `CHAP_00` | **Einleitung: Warum guter Kaffee kein Zufall ist** | Einleitung | 100 | 108 | `final` | `META_EXTRAKTION`, `CASE_HANDFILTER` | — |
| `CHAP_01` | **Kapitel 1: Bohne, Mahlgrad und Wasser** | Teil 1 — Grundlagen | 110 | 138 | `final` | `ART_60G_REGEL` | `META_EXTRAKTION` (USES) |
| `CHAP_02` | **Kapitel 2: Schritt-für-Schritt-Brührezept & Fehlerdiagnose** | Teil 2 — Umsetzung | 110 | 136 | `final` | — | `CASE_HANDFILTER` (EXTENDS), `ART_60G_REGEL` (EXTENDS), `META_EXTRAKTION` (USES), `CHAP_01` (DEPENDS_ON) |
| **GESAMT** | **3 Kapitel** | — | **320** | **382** | — | — | — |

---

## 3. Tragende Konzepte & Metaphern (Einmal einführen, durchgehend nutzen)

| ID | Konzept / Metapher | Eingeführt in | Weiterverwendet in | Verbindliche Regel |
|---|---|---|---|---|
| `META_EXTRAKTION` | **Goldene Extraktionsregel (Sauer → Süß → Bitter)** | `CHAP_00` | `CHAP_01`, `CHAP_02` | Wird einmalig in der Einleitung erklärt und in späteren Kapiteln zur Fehlerdiagnose herangezogen. |

---

## 4. Durchgehende Beispiele, Figuren, Artefakte & Entscheidungen

| ID | Knoten | Typ | Betroffene Kapitel | Verbindliche Regel |
|---|---|---|---|---|
| `CASE_HANDFILTER` | **Durchgehendes Beispiel: 500 ml Handfilter am Morgen** | `use_case` | `CHAP_00` (INTRODUCES), `CHAP_02` (EXTENDS) | Konsistente Zielmenge 500 ml Wasser + 30 g mittel-fein gemahlener Kaffee in allen Praxisbeispielen. |
| `ART_60G_REGEL` | **60-Gramm-Faustregel & Brüh-Checkliste** | `artifact` | `CHAP_01` (INTRODUCES), `CHAP_02` (EXTENDS) | Wird in Kapitel 1 eingeführt (60 g pro Liter) und in Kapitel 2 auf das 500-ml-Rezept angewendet. |

---

## 5. Sperrliste (Gestrichene Altlasten & Entwurfsreste — Automatische Prüfung)

| ID | Altbestand / Kategorie | Verbotene Signalwörter | Regel |
|---|---|---|---|
| `FORBID_ALTLASTEN` | **Verworfene Begriffe & Entwurfsreste** | `Kapselmaschine`, `TODO`, `PLATZHALTER` | Keine Kapselsysteme und keine unfertigen Entwurfsmarker im finalen Manuskript. |
