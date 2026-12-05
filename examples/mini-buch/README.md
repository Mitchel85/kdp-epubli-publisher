# Mini-Beispielbuch: „Kaffee perfekt brühen“

Dieses kleine, komplett themenneutrale Demobuch zeigt in 3 kurzen Kapiteln, wie `book_config.json`, der **Buch-Abhängigkeitsgraph (`book_graph.json`)** und die Build-Skripte zusammenspielen.

- Sieh dir direkt das automatisch erzeugte Steuerungs-Cockpit an: **[DEPENDENCY_GRAPH.md](DEPENDENCY_GRAPH.md)**

## In 10 Sekunden selbst ausprobieren

Aus diesem Ordner (`examples/mini-buch/`) heraus:

```bash
# 1. Abhängigkeitsgraph rendern & Konsistenz prüfen (Sperrliste, Anrede, Reihenfolge, Wortbudget)
python ../../skills/kdp-epubli-book-builder/scripts/graph_tool.py render --graph book_graph.json

# 2. Blast-Radius einer Änderung am Kernkonzept „Goldene Extraktionsregel“ anzeigen
python ../../skills/kdp-epubli-book-builder/scripts/graph_tool.py impact META_EXTRAKTION --graph book_graph.json

# 3. Gesamtmanuskript, KDP-Druck-DOCX und Kindle-EPUB 3 bauen
python ../../skills/kdp-epubli-book-builder/scripts/build_manuscript.py --config book_config.json
python ../../skills/kdp-epubli-book-builder/scripts/build_print_docx.py --config book_config.json --format kdp
python ../../skills/kdp-epubli-book-builder/scripts/build_epub.py --config book_config.json
```

Die erzeugten Dateien landen in `examples/mini-buch/build/` (per `.gitignore` vom Repo ausgeschlossen).
