# Referenz: Amazon Ads Mathematik, 10 Profi-Mechaniken, Negatives & Optimierungs-Rhythmus

## 1. Break-even-ACOS, Max-CPC (RPC) & TACoS (Schnellrechner)

Amazon zeigt den ACOS bezogen auf den **Brutto-Verkaufspreis**, du verdienst aber nur deine **KDP-Tantieme**:

| Kennzahl | Formel | Beispiel DE Taschenbuch (`19,99 €`, Tantieme `8,40 €`) | Beispiel US Paperback (`$14.99`, Tantieme `$4.94`) |
|---|---|---|---|
| **Break-even-ACOS** | `Tantieme / Bruttopreis × 100` | `8,40 / 19,99 = 42,0 %` | `4.94 / 14.99 = 33,0 %` |
| **Max-CPC bei 12 % CVR (warm, 5+ ★)** | `Tantieme × 0,12` | `1,01 €` *(Ziel-CPC `0,50–0,70 €`)* | `$0.59` *(Ziel-CPC `$0.35–$0.50`)* |
| **Max-CPC bei 8 % CVR (kalt, 1–3 ★)** | `Tantieme × 0,08` | `0,67 €` | `$0.40` |
| **Echter Brutto-TACoS** | `Gesamt-Ad-Spend / Gesamt-Buchumsatz` | Ziel: `< 20–25 %` | Ziel: `< 20–25 %` |
| **Echter Tantiemen-TACoS** | `Gesamt-Ad-Spend / Gesamte KDP-Tantiemen` | Ziel: deutlich `< 100 %` (Netto-Gewinn!) | Ziel: deutlich `< 100 %` |

*(Automatische Berechnung + Bulk-CSV-Auswertung über `python scripts/rpc_optimizer_cli.py`!)*

---

## 2. Die 5 gefährlichsten Amazon-Ads-Fallen (vor jedem Start prüfen!)

1. **„Dynamische Gebote – erhöhen und senken“ + Top-of-Search-Boost:**
   - Amazon multipliziert beide Aufschläge: `0,68 € × 1,35 (+35 % ToS) × 2,0 (Up) = 1,84 €` Max-CPC!
   - **Regel:** Außer bei isolierten Rank-Hijack-SKCs (*Feste Gebote* + Mini-Basisgebot) **immer „Dynamische Gebote – nur senken“** verwenden.
2. **Automatische Event- / Weihnachts-Gebotsregeln:**
   - Beim Erstellen neuer Kampagnen aktiviert Amazon im Campaign Builder saisonal oft automatisch eine **+50-%-Regel für geplante Gebote**.
   - **Regel:** Beim Anlegen explizit abwählen und im Menü **Gebotsregeln** verifizieren (`0` unerwünschte Regeln aktiv).
3. **Metadaten-Ads-Mismatch (0 Impressionen trotz Gebot!):**
   - Wenn dein Haupt-Werbekeyword weder im Titel/Untertitel noch in den **7 KDP-Backend-Keywords** steht, vergibt Amazon einen schlechten Relevanz-Score → `0` Top-of-Search-Impressionen.
   - **Regel:** Vor dem Ads-Start immer `scripts/keyword_research.py` laufen lassen und die wichtigsten Käufer-Suchbegriffe synchron in den 7 Backend-Keywords verankern!
4. **Amazon-Autocomplete- & Homonym-Fallen:**
   - Manche Fach- oder Markenbegriffe korrigiert Amazon in der Büchersuche automatisch auf völlig fremde Bestseller, Kinderbücher oder Spielzeug (z. B. kurze Tech-Namen → Kinderbuch/Tiername).
   - **Regel:** Jeden Kernbegriff vorab per `keyword_research.py` in `stripbooks` prüfen und alle erkannten Störwörter sofort als **Negative Wortgruppe** sperren.
5. **eBook & Taschenbuch in derselben Standard-Anzeigengruppe:**
   - Amazon schiebt oft > 50 % der Klicks auf das billigere eBook bei identischem CPC → ACOS explodiert.
   - **Regel:** Alle Such- und SKC-Kampagnen nur auf das **Taschenbuch**; alle Formate gemeinsam gehören nur in die **`0,10 €` Staubsauger-Kampagne** (und getrennt in den **Defensiven Burggraben**).

---

## 3. Blaupause für das modulare Profi-Kampagnen-Setup (pro Marktplatz)

| Kampagnen-Typ | Gebotsstrategie | Basisgebot | Top-of-Search | Zweck & Beworbenes Format |
|---|---|---:|---:|---|
| **SKC (3–5×, je 1 Exact-KW)** | *Nur senken* (oder *Feste Gebote* für #1 Rank-Hijack) | `0,14–0,18 €` | **`+250 % bis +350 %`** | **Placement-Multiplier-Hacking:** Effektiv `0,60–0,70 €` oben auf Seite 1, verhungert auf Produktseiten! Nur Taschenbuch; Exact-KW in Sammel-Kampagne pausieren! |
| **Manuell Sammel-Kampagne** | *Nur senken* | `0,35–0,65 €` | `+25 % bis +35 %` | Long-Tail Exact & Phrase (3-Stufen-Gebote); nur Taschenbuch. |
| **Auto (4-Wege-Spaltung)** | *Nur senken* | Enge `0,45–0,48 €` · Ersatz `0,32–0,35 €` · Entf. `0,15–0,20 €` · **Ergänzungen: Aus** | `0 %` | Gezähmter Suchbegriffs-Scanner ohne Produktseiten-Rauschen; nur Taschenbuch. |
| **Staubsauger (Catch-All)** | *Nur senken* | **`0,08–0,12 €`** *(hohes Budget `20–25 €`)* | `0 %` | **Alle Formate** (eBook + TB + HC); saugt abends/nachts billige Nischen-Klicks ab. |
| **Category Sniper (Refined)** | *Nur senken* | `0,28–0,35 €` | `0 %` | 2–3 Zielkategorien **verfeinert auf Preis ≥ eigener Buchpreis & Bewertung `0–3` ★** (Frust-Käufer!). Nur Taschenbuch. |
| **Defensiver Burggraben** | *Nur senken* | `0,18–0,25 €` | `0 %` | 3 AGs (`Genau passend`): TB+HC → eBook (Upsell), HC+eBook → TB (Schutz), TB → HC (Schutz). |
| **Wettbewerber ASINs (Also-Bought)** | *Nur senken* | `0,35–0,45 €` | `0 %` | 5–10 meistverkaufte / teurere / schwächer bewertete Wettbewerber-ASINs (`Genau passend`) + ggf. eigene Vorgänger-ASIN. |

---

## 4. Negative-Keyword-Starterliste (DE & EN — an Genre & Autocomplete anpassen)

- **Deutsch (Negative Wortgruppe):** `kostenlos`, `gratis`, `kostenlose ebooks`, `gebraucht`, `hörbuch` *(falls keines existiert)*, `kinderbuch`, `kinder`, `senioren`, `thriller`, `roman` *(bei Sachbüchern)*, `geschenk`, `scanner`, sowie fachfremde Autocomplete-Störwörter.
- **Englisch / US (Negative Wortgruppe):** `free`, `coloring book`, `children`, `kids`, `seniors`, `novel`, `fiction`, `audiobook` *(falls keines existiert)*, `toy`, `lego`, `board books`, sowie fachfremde Autocomplete-Störwörter.

---

## 5. Zweckmäßiger Optimierungs-Rhythmus (deterministisch + hybrid)

| Zyklus | Modus | Konkrete Prüfpunkte & Entscheidungen |
|---|---|---|
| **Täglich** | **Deterministisch (`0 €`)** | Optional automatischer Trendradar (`keyword_research.py`) für neue Buch-Suchbegriffe. **Keine täglichen Gebotsänderungen!** |
| **Alle 7–10 Tage** | **Bulk-Sheet + RPC-Engine** | Amazon-Ads-Bulk-Report & KDP-Berichte auswerten (`rpc_optimizer_cli.py`):<br>• Relevante Keywords mit `≥ 12–15` Klicks / `0` Sales → **-25 % Bid-Down** (nicht reflexartig auf Negativ!)<br>• Offensichtlicher Müll oder `≥ 22` Klicks / `0` Sales → **Negativ Exakt/Wortgruppe**<br>• Auto-/Phrase-Gewinner (`≥ 2` Sales oder `CTR ≥ 2,5 %`) → in eigene **SKC** befördern<br>• **TACoS** (inkl. Organik) prüfen |
| **Alle 14 Tage** | **Tiefen-Optimierung** | Placement-Bericht prüfen (*Top of Search* vs. *Produktseiten*), Also-Bought-ASINs rotieren, Category-Sniper-Refinements & internationale Preise benchmarken, Gebotsregeln prüfen (`0` unerwünschte Event-Regeln). |
| **Monatlich** | **Conversion & Assets** | Bewertungs-Wachstum (Ziel mind. `10` echte Rezensionen), A+ Content & 100-Zeichen-Alt-Texte, 10-%-Leseprobe, epubli-/VLB-Verkäufe, externer Traffic (LinkedIn-Karussell, Newsletter). |
| **Tag 90 (Meilenstein)** | **KDP Select vs. Wide** | Prüfen, ob KENP `< 15 %` der Gesamttantiemen → Auto-Verlängerung auslassen und eBook am Folgetag über **Tolino Media** (DE) / **Draft2Digital** (EN) „wide“ veröffentlichen. |
