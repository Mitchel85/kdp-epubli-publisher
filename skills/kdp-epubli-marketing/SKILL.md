---
name: kdp-epubli-marketing
description: >-
  Vollständiger, themenneutraler Marketing-, Ads- und Vertriebs-Skill für Self-Publisher
  auf Amazon KDP und epubli (VLB / Thalia / Buchhandel). Aktivieren für: objektive
  Keyword- & Backend-Analyse (Amazon Books Autocomplete + Google Suggest), Amazon A+
  Content (5 Module + 100-Zeichen Alt-Text-SEO), fortgeschrittene Amazon-Ads-Architektur
  (SKC + Placement-Multiplier-Hacking, Staubsauger/Catch-All, 4-Wege-Auto-Spaltung,
  Category-Refinement-Sniper, Defensiver ASIN-Burggraben, Also-Bought-Infiltration,
  RPC/Bid-Down-Mathematik & TACoS), KDP Select vs. Wide-Vertrieb (epubli / Tolino Media /
  Buchpreisbindung), LinkedIn-PDF-Karussells sowie regelmäßige Optimierungs-Rhythmen.
---

# KDP & epubli Marketing, Profi-Ads & Wide-Vertrieb (Praxis-Playbook)

Dieser Skill bündelt alle datenerprobten Marketing-, Werbe-, Metadaten- und Vertriebsstrategien für Bücher auf **Amazon KDP** und im **deutschen Buchhandel (epubli / VLB / Tolino Media)**. Er ist vollständig **themenneutral** für beliebige Sach-, Fach-, Ratgeber- und Themenbücher (DE & EN/US) einsetzbar.

Alle Formeln, Kampagnen-Blaupausen, Fallen-Checklisten und Rhythmus-Tabellen liegen in `references/ads_and_distribution_playbook.md`; direkt lauffähige Skripte (`keyword_research.py`, `rpc_optimizer_cli.py`, `build_aplus_template.py`, `build_linkedin_carousel_template.py`) liegen in `scripts/`.

---

## Säule 1: Die Produktseite perfektionieren (BEVOR Geld in Ads fließt!)

Bezahlte Werbung auf eine unfertige Produktseite verbrennt Budget. Zuerst diese 6 Grundlagen fertigstellen:

1. **Preis-Treppe mit allen 3 Formaten (Preisanker-Effekt):**
   - **Kindle eBook:** bis max. `9,99 €` / `$9.99` (Obergrenze für 70 % Tantieme).
   - **Taschenbuch:** Haupt-Umsatzträger (z. B. `16,99–24,99 €` je nach Umfang; auf Amazon.de Nettopreis = `Brutto / 1,07` eingeben). **Internationaler Preis-Check (US/UK):** Bei dünneren/übersetzten Ausgaben (`< 100` Seiten) immer gegen die Top-3-Wettbewerber auf `amazon.com` benchmarken — liegt dein Paperback über Platz 1 mit 50+ Bewertungen, lieber mit `$14.99` starten!
   - **Gebundene Ausgabe (Hardcover):** ca. `+10 €` über dem Taschenbuch (0 € Fixkosten, derselbe Innenteil, wirkt als starker psychologischer Preisanker!).
2. **Buchbeschreibung (HTML) & 10-%-Leseprobe:**
   - Starker Einstiegssatz (Pain Point) → konkrete Bullet-Liste (*„Nach der Lektüre können Sie …“*) → *„Für wen ist dieses Buch?“* → **„Für wen NICHT?“** (verhindert Fehlkäufe und schlechte Rezensionen!).
   - **10-%-Leseproben-Regel:** Impressum & Autorenvita ans Buchende schieben (siehe `kdp-epubli-book-builder`), damit mobile Käufer sofort beim Inhaltsverzeichnis und dem Problem-Hook landen statt auf 2–3 Seiten Rechtstexten.
3. **Objektive Keyword-Recherche & Metadaten-Ads-Sync (7 Backend-Keywords à max. 50 Zeichen + 3 Kategorien):**
   - **Nie aus dem Bauch raten!** Zuerst `python scripts/keyword_research.py --market DE --seeds "..."` (und analog `--market US`) laufen lassen: Fragt echte **Amazon-Bücher-Suchvorschläge (`stripbooks`)** + **Google Suggest** ab (0 € Toolkosten!).
   - **KRITISCHE METADATEN-ADS-SYNC-REGEL:** Jedes deiner Haupt-Werbekeywords MUSS auch im Titel/Untertitel oder in den **7 KDP-Backend-Keywords** vorkommen — sonst stuft Amazon deinen Relevanz-Score niedrig ein und liefert in den Ads trotz gutem Gebot `0` Top-of-Search-Impressionen aus!
   - **Amazon-Autocomplete-Falle abfangen:** Prüfe vor dem Ads-Start immer, ob Amazon einen Fachbegriff in der Büchersuche automatisch auf ein völlig fremdes Produkt/Kinderbuch korrigiert (oder mit Spielzeug/Tieren verwechselt) → solche Störwörter sofort ab Tag 1 als **Negative Wortgruppe** sperren!
   - Keine Wortwiederholungen in den 7 Backend-Feldern; Titelwörter müssen nicht wiederholt werden. Mindestens 1–2 **spitze Nischen-Kategorien** wählen, in denen schon wenige Verkäufe für Top 100 reichen.
4. **Amazon A+ Content – alle 5 Module + 100-Zeichen Alt-Text-Hacking (`970×300` & `970×600 px`):**
   - Nutze `scripts/build_aplus_template.py` + `scripts/aplus_config.example.json` (Hero-Banner, Vergleichsmatrix, Aufbau/Einblicke, jargonfreie Kernprinzipien, Zielgruppen & Über den Autor).
   - **A+ ALT-TEXT-HACKING (SEO-Hebel!):** Während sichtbarer A+-Fließtext kaum für die Amazon-Suche indexiert wird, werden die **Bild-Keywords (Alt-Texte, max. 100 Zeichen je Bild)** sehr wohl von Google und semantisch ausgewertet! Fülle jedes Bild mit **90–100 Zeichen** relevanter Synonyme, Fachjargon, englischer Begriffe und Suchvarianten (ohne sichtbare Textqualität zu beeinträchtigen).
   - **KRITISCHE A+-REGELN:**
     - **Ehrlichkeit gegen das Buch prüfen:** Niemals Features bewerben, die im Buch (oder einer gekürzten/übersetzten Ausgabe) fehlen!
     - **Alle Format-ASINs manuell verknüpfen:** Ein neues Hardcover erbt A+ Content **nicht** automatisch — nach Livegang im A+ Content Manager ergänzen.
     - **Getrennte Marktplätze beachten:** `kdp.amazon.de` und `kdp.amazon.com` verwalten A+ Content getrennt (und erfordern oft getrennte Logins).
     - Keine Preise, keine URLs, keine QR-Codes, keine zeitgebundenen Rabatt-Sprüche in A+-Bildern.
5. **Social Proof (erste 5–10 echte Rezensionen):**
   - Der größte Conversion- und CTR-Hebel auf der Suchergebnisseite (`★★★★★ (1)` vs. `★★★★★ (8+)`). Frühe Leser, Fachkontakte oder Leser am Buchende freundlich um eine ehrliche 2-Satz-Bewertung bitten (niemals bezahlte/manipulierte Reviews!).

---

## Säule 2: Amazon Ads — Profi-Architektur (die 8 wirksamsten Mechaniken)

Amazons A9/A10-Algorithmus optimiert auf **Umsatz pro Impression** und **Verkaufsgeschwindigkeit pro Keyword**. Vor jeder Kampagne immer zuerst `python scripts/rpc_optimizer_cli.py` (oder die Formeln in `references/ads_and_distribution_playbook.md`) nutzen:

$$\text{Break-even-ACOS} = \frac{\text{Tantieme}}{\text{Bruttopreis}} \qquad \text{Max-CPC} = \text{Tantieme} \times \text{Conversion-Rate} \qquad \text{TACoS} = \frac{\text{Werbeausgaben}}{\text{Gesamtumsatz (Ads + Organisch)}}$$

### Zwei tödliche Budget-Fallen ZUERST entschärfen!
1. **Up-and-Down-Multiplikator-Falle:** **Niemals** *„Dynamische Gebote – erhöhen und senken“* zusammen mit einem Top-of-Search-Zuschlag aktivieren! Amazon multipliziert beides ($\text{Gebot} \times (1 + \text{ToS}) \times 2{,}0$) → aus `0,68 €` werden unbemerkt `1,84 €` Max-CPC! Standard ist **immer „Dynamische Gebote – nur senken“** (einzige gezielte Ausnahme: isolierte Rank-Hijack-SKC mit *Feste Gebote* und niedrigem Basisgebot).
2. **Automatische Event-/Weihnachts-Gebotsregeln:** Im Campaign Builder hängt Amazon saisonal oft heimlich eine vorangehakte **+50-%-Gebotsregel** an neue Kampagnen an → beim Erstellen **immer abwählen** und regelmäßig unter *Gebotsregeln* prüfen (`0` unerwünschte Regeln aktiv!).

### Das modulare Kampagnen-Portfolio (pro Marktplatz getrennt, Fokus Taschenbuch-ASIN)
1. **Single Keyword Campaigns (SKC) + Placement-Multiplier-Hacking (Top-3–5 Money-Keywords):**
   - Isoliere deine 3–5 wichtigsten Exact-Keywords in jeweils eine **eigene 1-Keyword-Kampagne** (nur Taschenbuch-ASIN) und **pausiere diese Exact-Keywords in der Sammel-Kampagne** (Anti-Kannibalisierung!).
   - **Placement-Multiplier-Trick („Top-of-Search-Falle“):** Drücke das Basisgebot brutal nach unten (`0,14–0,18 €`, *Nur senken* oder *Feste Gebote* für Rank-Hijack) und setze **Oberste Suchergebnisse (1. Seite) auf `+250 %` bis `+400 %`** (`Produktseiten: 0 %`). Effekt: Oben auf Seite 1 bietest du kompetitive `0,60–0,70 €`, während schwache Produktseiten bei `0,15 €` mathematisch verhungern!
2. **Manuelle Sammel-Kampagne (3-Stufen-Gebote für Long-Tail & Phrase):**
   - Alle übrigen recherchierten Keywords nach Kaufnähe gestaffelt (Tier 1 Exact, Tier 2 Nischen-Phrase, Tier 3 breite Begriffe defensiv), Strategie **Nur senken**, moderate Top-of-Search-Anpassung (`+25–35 %`), plus marktplatzspezifische Negative-Wortgruppe-Liste.
3. **4-Wege-Auto-Spaltung (gezähmter Keyword-Scanner):**
   - `Enge Übereinstimmung` (Close Match) & `Ersatzprodukte` (Substitutes) moderat/aktiv halten; `Entfernte Übereinstimmung` (Loose Match) stark drosseln (z. B. `0,15–0,20 €`); `Ergänzungen` (Complements — oft 80 % Klick-lose Produktseiten-Impressionen!) pausieren.
4. **Die „Staubsauger“-Kampagne (Catch-All / Lottery):**
   - Eine einzige Auto-Kampagne mit **allen Buchformaten** (eBook + Taschenbuch + Hardcover), hohem Tagesbudget (`20–25 €`, wird nicht verbraucht), **Nur senken** und absurd niedrigem Gebot **`0,08–0,12 €`** + Negativ-Starterliste. Saugt abends/nachts billige Nischen-Klicks für Cent-Beträge ab!
5. **Category-Refinement-Sniper (Frust-Käufer abgreifen):**
   - Manuelle Produkt-Ausrichtung → 2–3 Zielkategorien, jede strikt **verfeinert (Refine)** auf **Preis ≥ eigener Buchpreis** UND **Bewertung `0–3` Sterne** (bzw. `≤ 3,5 ★`), Gebot `0,28–0,35 €`. Deine Anzeige erscheint exakt dann, wenn Käufer nach schlechten Bewertungen überteuerter Bücher eine bessere Alternative suchen!
6. **Defensiver ASIN-Burggraben (Self-Targeting & Format-Upselling):**
   - Eigene Formate gezielt aufeinander schalten (`Genau passend`, Gebot `0,18–0,25 €`, *Nur senken*):
     - AG 1: **Taschenbuch + Hardcover** → zielt auf eigene **eBook-ASIN** (Upsell auf margenstarkes Print!)
     - AG 2: **Hardcover + eBook** → zielt auf eigene **Taschenbuch-ASIN** (blockt Wettbewerber!)
     - AG 3: **Taschenbuch** → zielt auf eigene **Hardcover-ASIN**
7. **„Also-Bought“-Graph-Infiltration (Wettbewerber-ASINs):**
   - Produkt-Ausrichtung (`Genau passend`, `0,35–0,45 €`) gezielt auf die **5–10 meistverkauften bzw. deutlich teureren/schlechter bewerteten Bücher** deiner Nische (+ ggf. eigene Vorgänger-ASIN als günstige Umleitung). Ziel: feste Verdrahtung im kostenlosen *„Kunden kauften auch“*-Karussell!
8. **Bid-Down statt Negativ-Reflex & TACoS-Steuerung:**
   - Ein fachlich relevantes Keyword nach 12–15 Klicks ohne Verkauf **nicht sofort auf Negativ** setzen — oft war nur das Gebot zu hoch! Stattdessen systematisch um **20–30 % herunterbieten (Bid-Down)**, bis es unter $\text{Max-CPC}$ profitabel wird oder ausläuft. Nur nachweislich irrelevante Suchbegriffe oder `>= 20–25` Klicks ohne Chance sperren!
   - Immer nach **Gesamt-TACoS** (inkl. organischer Verkäufe aus KDP-Berichten) steuern — einzelne Ranking-SKCs dürfen temporär höheren ACOS fahren, solange der Konto-TACoS gesund bleibt.

---

## Säule 3: Wide-Vertrieb außerhalb von Amazon (Thalia, Hugendubel, Buchhandel)

1. **KDP „Erweiterter Vertrieb“ reicht in Deutschland nicht:**
   - Beliefert fast nur US/UK (Ingram), **kein Eintrag im deutschen VLB (Verzeichnis Lieferbarer Bücher)** → Thalia, Hugendubel, lokale Buchhandlungen und Firmen-/Behörden-Beschaffer (Bestellung auf Rechnung ohne Amazon-Konto!) können das Buch darüber nicht regulär bestellen.
2. **KDP Select kritisch prüfen (90-Tage-Exklusivität für eBooks):**
   - Bei Fach-, Sach- und B2B-Büchern bringen KENP-Seiten über Kindle Unlimited oft nur Cent- oder niedrige Euro-Beträge, sperren aber **Thalia / Tolino / Apple Books / Kobo** und direkte Team-Lizenzen.
   - Wenn KENP `< 15 %` der Gesamttantiemen liegt: **Automatische Verlängerung in KDP sofort abwählen**, Ablaufdatum im Kalender/Cronjob vermerken und am Tag danach das eBook „wide“ über **Tolino Media** (DE) bzw. **Draft2Digital** (EN) veröffentlichen!
3. **Paralleles Print-Buch im deutschen Buchhandel (0 € Fixkosten):**
   - Über **epubli** (DIN A5, 0 € Grundgebühr, kostenlose epubli-ISBN, automatischer VLB-Eintrag) parallel zu Amazon KDP veröffentlichen.
   - **Pflicht:** Deutsche **Buchpreisbindung** (Bruttopreis überall auf den Cent identisch!) und eigene/epubli-ISBN (niemals die kostenlose KDP-ISBN außerhalb von Amazon verwenden).

---

## Säule 4: Externer Traffic, A10-Multiplikator & Organischer Launch-Funnel

- **Externer Traffic & Canonical-URLs (A10-Boost):** Amazon belohnt externe Käufer (LinkedIn, Newsletter, Fachblog, YouTube) überproportional im Ranking. Immer saubere Canonical-URLs (`https://www.amazon.de/dp/<ASIN>`) nutzen — und für Behörden/Unternehmen zusätzlich die **Buchhandels-ISBN** (Bestellung auf Rechnung) nennen.
- **Organischer Search-Find-Buy-Impuls:** Bei warmen Kontakten/Newsletter-Lesern (100 % ehrlich, niemals mit Kaufanreizen!) statt Direktlink gelegentlich einfach das Hauptkeyword nennen (*„Auf Amazon einfach nach `<Hauptkeyword>` suchen“*) — organische Suche → Klick → Kauf ist das stärkste Ranking-Signal.
- **LinkedIn-PDF-Karussell (4:5 Hochformat, `1080×1350 px`, 5 Folien):**
  - Nutze `scripts/build_linkedin_carousel_template.py` (Pain-Point-Hook statt „Ich habe ein Buch geschrieben“, Dokumenttitel `< 58` Zeichen, Link in den 1. Kommentar!).

---

## Säule 5: Zweckmäßiger Optimierungs-Rhythmus (deterministisch vor KI!)

Nicht täglich nervös an Geboten drehen (2–3 Tage Lernphase + 2–5 Tage Print-Versandverzug bei KDP!). Stattdessen einen festen Rhythmus fahren (siehe Detail-Tabelle in `references/ads_and_distribution_playbook.md`):
- **Täglich (deterministisch, 0 €):** Optional automatischer Trend- & Keyword-Radar (`keyword_research.py`) — keine täglichen Gebotsänderungen!
- **Wöchentlich (alle 7–10 Tage):** KDP-Berichte + Amazon-Ads-Bulk-Export (`.xlsx`/`.csv`) auswerten → `rpc_optimizer_cli.py` laufen lassen → 25-%-Bid-Downs, neue Negatives, SKC-Harvester-Kandidaten & TACoS-Check.
- **14-täglich:** Placement-Multiplier-Check, Also-Bought-ASINs, Category-Sniper-Refinements & internationaler Preis-Check.
- **Monatlich & Meilensteine:** A+-Alt-Texte/Conversion, 10-%-Leseprobe, epubli-/VLB-Honorar und KDP-Select-Ausstiegstermine (Tag 90).
