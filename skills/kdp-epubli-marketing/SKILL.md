---
name: kdp-epubli-marketing
description: >-
  Vollständiger, themenneutraler Marketing- und Vertriebs-Skill für Self-Publisher
  auf Amazon KDP und epubli (VLB / Thalia / Buchhandel). Aktivieren für:
  Amazon A+ Content (5 Module), Amazon Ads (Break-even-ACOS, 3-Stufen-Gebots-Setup,
  Auto-Zähmung, Suchbegriffs- & TACOS-Evaluation), KDP-Select-Entscheidung vs.
  Wide-Vertrieb (epubli / Tolino Media / Buchpreisbindung) sowie organische
  Launch-Funnels (LinkedIn-PDF-Karussell & Rezensionsaufbau).
---

# KDP & epubli Marketing & Wide-Vertrieb (Praxis-Playbook)

Dieser Skill bündelt alle datenerprobten Marketing-, Werbe- und Vertriebsstrategien für Bücher auf **Amazon KDP** und im **deutschen Buchhandel (epubli / VLB / Tolino Media)**. Er ist vollständig **themenneutral** für beliebige Sach-, Fach-, Ratgeber- und Themenbücher einsetzbar.

Alle Formeln, Starterlisten und Auswertungs-Checklisten liegen in `references/ads_and_distribution_playbook.md`; generische Skripte für A+ Content und LinkedIn-Karussells liegen in `scripts/`.

---

## Säule 1: Die Produktseite perfektionieren (BEVOR Geld in Ads fließt!)

Bezahlte Werbung auf eine unfertige Produktseite verbrennt Budget. Zuerst diese 5 Grundlagen fertigstellen:

1. **Preis-Treppe mit allen 3 Formaten (Preisanker-Effekt):**
   - **Kindle eBook:** bis max. `9,99 €` (Obergrenze für 70 % Tantieme auf Amazon.de).
   - **Taschenbuch:** Haupt-Umsatzträger (z. B. `16,99–24,99 €` je nach Umfang; auf Amazon.de Nettopreis = `Brutto / 1,07` eingeben).
   - **Gebundene Ausgabe (Hardcover):** ca. `+10 €` über dem Taschenbuch (0 € Fixkosten, derselbe Innenteil, wirkt als starker psychologischer Preisanker!).
2. **Buchbeschreibung (HTML) mit klarer Qualifizierung:**
   - Starker Einstiegssatz (Pain Point) → konkrete Bullet-Liste (*„Nach der Lektüre können Sie …“*) → *„Für wen ist dieses Buch?“* → **„Für wen NICHT?“** (verhindert Fehlkäufe und schlechte Rezensionen!).
3. **7 Backend-Keywords (je max. 50 Zeichen) & 3 Kategorien:**
   - Begriffe aus Titel/Untertitel nicht in den Backend-Keywords wiederholen (Amazon indexiert sie ohnehin).
   - Mindestens 1–2 **spitze Nischen-Kategorien** wählen, in denen schon wenige Verkäufe für eine Top-100-Platzierung reichen.
4. **Amazon A+ Content – alle 5 Module nutzen (`970×300` & `970×600 px`):**
   - Nutze `scripts/build_aplus_template.py` + `scripts/aplus_config.example.json`:
     - **Modul 1 (Hero-Banner, `970×300`):** Cover + Hauptnutzen + 3–4 prägnante Badges.
     - **Modul 2 (Vergleichsmatrix, `970×600`):** „Vorher / typische Alternativen vs. Weg dieses Buchs“.
     - **Modul 3 (Aufbau & Einblicke, `970×600`):** Kapitel-/Stufenübersicht + ggf. echte Blicke ins Buch.
     - **Modul 4 (Kernprinzipien / Vorteile, `970×600`):** 4–6 **jargonfreie, sofort lesbare** Regeln oder Ergebnisse (keine kryptischen Fachbegriffe oder interne Schlagworte!).
     - **Modul 5 (Zielgruppe & Über den Autor, `970×600`):** 4 Zielgruppen-Kacheln + seriöse Autoren-Vorstellung (massiver Vertrauenshebel ohne bekannten Verlag!).
   - **KRITISCHE A+-REGELN:**
     - **Ehrlichkeit gegen das Buch prüfen:** Jede Grafik-Behauptung gegen das echte Manuskript abgleichen – niemals Features bewerben, die im Buch (oder in einer übersetzten Fassung) fehlen!
     - **Alle Format-ASINs manuell verknüpfen:** Ein neues Hardcover erbt A+ Content **nicht** automatisch – nach Livegang die Hardcover-ASIN im A+ Content Manager (`kdp.amazon.de` / `kdp.amazon.com`) ergänzen!
     - **A+-Richtlinien einhalten:** Keine Preise, keine URLs, keine QR-Codes, keine zeitgebundenen Rabatt-Sprüche in A+-Bildern.
5. **Social Proof (erste 5–10 echte Rezensionen):**
   - Erst ab ~5 verifizierten Bewertungen skaliert Werbung sauber. Frühe Leser, Kontakte oder Leser am Buchende freundlich um eine ehrliche Bewertung bitten (niemals bezahlte/manipulierte Reviews!).

---

## Säule 2: Amazon Ads – Profitable 3-Stufen-Architektur (statt Geldverbrennen!)

Vor jeder Kampagne **zuerst den echten Break-even-ACOS ausrechnen** (Details in `references/ads_and_distribution_playbook.md`):

$$\text{Break-even-ACOS} = \frac{\text{KDP-Tantieme pro Buch}}{\text{Brutto-Verkaufspreis}}$$

*(Beispiel: `8,41 €` Tantieme ÷ `19,99 €` = **42 % Break-even-ACOS**. Alles darüber ist realer Verlust!)*

### Die 5 erprobten Praxisregeln für Amazon Ads
1. **Format-Disziplin (IMMER prüfen!):**
   - Bei Sach- und Fachbüchern konvertiert das **Taschenbuch** erfahrungsgemäß deutlich besser als eBook oder Hardcover (Amazon schiebt sonst oft > 50 % des Budgets in billige eBook-Klicks mit > 150 % ACOS!).
   - **Standard-Empfehlung:** In den Kampagnen zunächst **ausschließlich die Taschenbuch-ASIN** bewerben. eBook & Hardcover profitieren gratis als „Halo“-Käufe auf derselben Produktseite!
2. **Kein Top-of-Search-Boost am Start (`0 %` lassen):**
   - Die Platzierung *„Weitere Suchergebnisse“ (Rest der Suche)* liefert oft deutlich niedrigere CPCs und besseren ACOS als teure Top-of-Search-Aufschläge (`+20 %`) oder breite *Produktseiten*.
3. **Auto-Kampagne gezähmt nutzen (als günstiger Keyword-Scanner):**
   - Gebotsstrategie: **„Dynamische Gebote – nur senken“**, Tagesbudget `2–3 €`.
   - *Enge & Entfernte Übereinstimmung* (Suchanfragen) moderat setzen (z. B. `0,45–0,48 €`).
   - *Ersatzprodukte & Ergänzungen* (riesige Produktseiten-Karussells mit Streuverlust!) stark drosseln (z. B. `0,25 €`) – sonst schlucken Produktseiten bis zu 90 % des Budgets!
   - **Sofort ab Tag 1 mindestens 15–20 themenfremde Negative Keywords einpflegen** (`kostenlos`, `gratis`, `kostenlose ebooks`, `roman`, `kinderbuch`, fremde Nachbarthemen).
4. **Manuelle Keyword-Kampagne im 3-Stufen-Gebotsmodell (Tagesbudget `2–3 €`):**
   - **Tier 1 – Scharfschützen (`Genau passend` / Exact, höheres Gebot z. B. `0,60–0,70 €`):** 5–8 extrem kaufnahe Zielbegriffe mit geringer Streuung.
   - **Tier 2 – Nischen-Wortgruppen (`Wortgruppe` / Phrase, mittleres Gebot z. B. `0,50–0,55 €`):** 8–12 klare Themen-Keywords.
   - **Tier 3 – Breite/teure Begriffe (defensiv `0,30–0,35 €`):** Hoher Wettbewerb → nur günstige Rest-Klicks mitnehmen.
   - Keine Multi-Länder-Auto-Kampagnen aufsetzen – immer 1 Kampagne pro Marktplatz (z. B. erst DE profitabel bekommen, bevor US/UK getestet wird).
5. **10-Tage-Evaluations-Rhythmus (nicht täglich fummeln!):**
   - Nach Start oder Gebotsänderung **10 Tage warten** (2–3 Tage Lernphase + 2–3 Tage Print-Versand-/Attributions-Verzögerung → 7 volle Netto-Tage).
   - Bei der Evaluation **immer Ads + KDP-Berichte zusammen prüfen** → echten **Tantiemen-TACOS** (`Werbeausgaben ÷ Gesamte KDP-Tantiemen inkl. organischer Verkäufe`) berechnen!
   - Suchbegriffe mit `>= 12–15` Klicks ohne Kauf als **Negativ Exakt** ausschließen; konvertierende Suchbegriffe aus Auto als **Exact** in Tier 1 übernehmen.

---

## Säule 3: Wide-Vertrieb außerhalb von Amazon (Thalia, Hugendubel, Buchhandel)

1. **KDP „Erweiterter Vertrieb“ reicht in Deutschland nicht:**
   - Beliefert fast nur US/UK (Ingram), **kein Eintrag im deutschen VLB (Verzeichnis Lieferbarer Bücher)** → Thalia, Hugendubel, lokale Buchhandlungen und Firmen-/Behörden-Beschaffer können das Buch darüber nicht regulär bestellen.
2. **KDP Select kritisch prüfen (90-Tage-Exklusivität für eBooks):**
   - Bei Fach-, Sach- und B2B-Büchern bringen KENP-Seiten über Kindle Unlimited oft nur wenige Euro im Quartal, sperren aber **Thalia/Tolino/Apple Books/Kobo** und direkte PDF-/Team-Lizenzen.
   - Wenn KENP < 15 % der Gesamttantiemen liegt: **Automatische Verlängerung in KDP sofort abwählen**, Ablaufdatum notieren und am Tag danach das eBook kostenlos über **Tolino Media** (oder epubli) „wide“ veröffentlichen!
3. **Paralleles Print-Buch im deutschen Buchhandel (0 € Fixkosten):**
   - Über **epubli** (DIN A5, 0 € Grundgebühr, kostenlose epubli-ISBN, automatischer VLB-Eintrag) oder BoD/tredition parallel zu Amazon KDP veröffentlichen.
   - **Pflicht:** Deutsche **Buchpreisbindung** (Bruttopreis überall auf den Cent identisch!) und eigene ISBN (niemals die kostenlose KDP-ISBN außerhalb von Amazon verwenden).

---

## Säule 4: Organischer Launch-Funnel (oft höherer ROI als Ads!)

- **Pain-Point-Hook statt „Ich habe ein Buch geschrieben“:** Auf LinkedIn/Social Media immer mit einem konkreten Alltagsproblem der Zielgruppe starten, den Nutzen in 4–5 kurzen Stichpunkten zeigen und die Diskussion über eine ehrliche Abschlussfrage anstoßen.
- **LinkedIn-PDF-Karussell (4:5 Hochformat, `1080×1350 px`, 5 Folien):**
  - Dokument-Uploads erzielen deutlich höhere Verweildauer & Reichweite als Einzelbilder mit Buchcover.
  - Nutze `scripts/build_linkedin_carousel_template.py` (Folie 1 Hook → Folie 2 Vergleich → Folie 3 Einblick/Praxis → Folie 4 Kernprinzipien → Folie 5 CTA + Formate + QR/Website).
  - Dokumenttitel in LinkedIn unter **58 Zeichen** halten!
- **1.-Kommentar-Regel:** Externe Links (Amazon, Begleitseite/Leseprobe) nicht in den Hauptpost, sondern direkt in den ersten Kommentar setzen.
