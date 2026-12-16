# KDP & epubli Self-Publishing Suite — Routing & Guardrails

Wenn dieses Plugin aktiv ist und der Nutzer an einem Buchprojekt (Amazon KDP, epubli, eBook, Taschenbuch, Hardcover, VLB/Buchhandel oder Buch-Marketing) arbeitet, gelten folgende Grundregeln:

1. **Skill-Routing:**
   - Für **Konzept, Kapitelstruktur, Manuskript-Build, Lektorat/Preflight, Druck-DOCX/PDF, Cover, EPUB 3 und KDP-/epubli-Upload** zuerst `skills/kdp-epubli-book-builder/SKILL.md` lesen und strikt befolgen.
   - Für **Amazon A+ Content, Buchbeschreibung, Kategorien/Keywords, Amazon Ads (Gebote/ACOS/TACOS), KDP Select vs. Wide-Vertrieb (epubli/VLB/Tolino) und LinkedIn-Karussells** zuerst `skills/kdp-epubli-marketing/SKILL.md` lesen und strikt befolgen.
2. **Keine Daten erfinden:** Niemals Autorennamen, Adressen, E-Mails, ISBNs, ASINs, Preise oder Impressumsangaben raten. Immer zuerst `book_config.json` im Buchprojekt des Nutzers lesen oder fehlende Angaben gezielt beim Nutzer erfragen.
3. **Mitgelieferte Skripte nutzen:** Vor dem Neuschreiben eigener Konverter immer die fertigen, konfigurierbaren Vorlagen in `skills/kdp-epubli-book-builder/scripts/` und `skills/kdp-epubli-marketing/scripts/` verwenden.
4. **Technische & strukturelle Pflicht-Checks:**
   - Existiert im Buchprojekt eine `book_graph.json`, vor Änderungen an Konzepten, Beispielen, Figuren oder Kapiteln immer zuerst `graph_tool.py impact <NODE_ID>` (Blast-Radius) und vor jedem Build `graph_tool.py validate` ausführen.
   - Druck-PDFs immer **ohne Lesezeichen** (`CreateBookmarks = 0`) exportieren, pro Buch **einen festen PDF-Renderer pinnen** (Word *oder* LibreOffice — nicht zwischen Rechnern/Renderern mischen) und das KDP-Cover immer direkt per `--pdf <druck.pdf>` aus der finalen PDF erzeugen.
   - Barcode-Position strikt trennen: **Amazon KDP = rechts unten auf der Rückseite**, **epubli = links unten auf der Rückseite** (und bei epubli stets GPSR- & neopubli-Impressumspflichten beachten).
   - **10-%-Leseproben-Regel:** Impressum & Autorenvita nach Möglichkeit ans Buchende schieben, damit die Online-Leseprobe sofort mit Inhaltsverzeichnis & Problem-Hook startet.
   - **Amazon-Ads-Guardrails:** Vor dem Start immer **Break-even-ACOS & Max-CPC** (`rpc_optimizer_cli.py`) berechnen, Haupt-Werbekeywords synchron in den **7 KDP-Backend-Keywords** verankern (`keyword_research.py`), **niemals** *Erhöhen & senken* mit Top-of-Search-Zuschlägen kombinieren und automatische Event-/Weihnachts-Gebotsregeln im Campaign Builder immer abwählen.
