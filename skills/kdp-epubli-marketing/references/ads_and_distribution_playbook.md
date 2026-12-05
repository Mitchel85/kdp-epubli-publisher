# Referenz: Amazon Ads Mathematik, Starter-Negatives & 10-Tage-Evaluation

## 1. Break-even-ACOS & Maximaler CPC (Schnellrechner)

Amazon zeigt den ACOS bezogen auf den **Brutto-Verkaufspreis**, du verdienst aber nur deine **KDP-Tantieme**:

| Kennzahl | Formel | Beispiel Taschenbuch (`19,99 €`, Tantieme `8,41 €`) |
|---|---|---|
| **Break-even-ACOS** | `Tantieme / Bruttopreis × 100` | `8,41 / 19,99 = 42,1 %` |
| **Max. Break-even-CPC (bei 10 % CR = 10 Klicks/Kauf)** | `Tantieme / 10` | `0,84 €` *(reales Gebot max. `0,65–0,70 €`)* |
| **Max. Break-even-CPC (bei 5 % CR = 20 Klicks/Kauf)** | `Tantieme / 20` | `0,42 €` *(gilt für breite Keywords & Auto!)* |
| **Echter Tantiemen-TACOS** | `Gesamt-Ad-Spend / Gesamte KDP-Tantiemen` | Ziel: deutlich `< 100 %` (sonst Verlust inkl. Organik!) |

### Typische Fallen aus der Praxis (vermeiden!)
- **eBook & Taschenbuch in derselben Anzeigengruppe:** Amazon leitet oft > 50 % der Klicks auf das eBook um (niedriger Preis, identischer CPC → ACOS oft `150–200 %`!). Formate immer getrennt testen – zuerst nur **Taschenbuch**.
- **Auto-Kampagne ohne Gebots-Differenzierung:** *Ersatzprodukte* & *Ergänzungen* erzeugen massenhaft billige Produktseiten-Impressionen mit sehr niedriger CTR (`0,05–0,15 %`) und fressen bis zu 90 % des Budgets. Immer auf `0,20–0,25 €` drosseln!
- **Multi-Länder-Kampagnen:** Eine Kampagne über 4–5 Länder verdeckt Verlustmärkte. Immer 1 Marktplatz pro Kampagne.

---

## 2. Negative-Keyword-Starterliste (Deutsch – an dein Genre anpassen)

Direkt beim Start jeder Auto- und Wortgruppen-Kampagne hinterlegen:
- **Negativ Exakt:** extrem generische 1-Wort-Begriffe deines Themas (z. B. `bücher`, `buch`, `ratgeber`, `ki`, `geschenk`)
- **Negativ Wortgruppe:** `kostenlos`, `gratis`, `kostenlose ebooks`, `gebraucht`, `hörbuch` *(sofern keines existiert)*, `kinderbuch`, `roman` *(bei Sachbüchern)*, `gebraucht`, sowie typische Fehl-Nachbarthemen (bei Fachbüchern z. B. `studium klausur`, `programmieren lernen`, `geld verdienen`, `trading`).

---

## 3. 10-Tage-Evaluations-Checkliste (nach Start oder Umbau)

1. **Klicks & Impressionen je Kampagne prüfen:**
   - `0 Klicks` nach 7–10 Tagen bei Tier-1-Exact-Keywords? → Gebot schrittweise um `+0,05 €` bis `+0,08 €` anheben (nie über Break-even-CPC!).
   - Viele Klicks auf Auto-Produktseiten ohne Kauf? → *Ersatzprodukte / Ergänzungen* auf `0,15–0,20 €` senken oder pausieren.
2. **Suchbegriffs-Bericht (Search Terms) auswerten:**
   - Jeder irrelevante Suchbegriff oder jeder Begriff mit `>= 12–15` Klicks und `0` Verkäufen → sofort als **Negativ Exakt** ausschließen!
   - Jeder Suchbegriff mit `>= 1–2` Verkäufen → als **Exact** in Tier 1 der manuellen Kampagne übernehmen.
3. **Format- & Platzierungs-Reiter prüfen:**
   - Welche Platzierung (*Erste Seite oben*, *Weitere Suchergebnisse*, *Produktseiten*) hat den besten ACOS? Nur dort optimieren, wo die Conversion stimmt.
4. **KDP-Berichte & TACOS gegenrechnen:**
   - Gesamte Werbeausgaben der letzten 30 Tage vs. gesamte KDP-Tantiemen (inkl. organischer Verkäufe & ggf. epubli-Honorar).
   - KENP-Seiten prüfen: Rechtfertigen die KENP-Einnahmen eine KDP-Select-Bindung? Falls nein → Auto-Verlängerung deaktivieren.
