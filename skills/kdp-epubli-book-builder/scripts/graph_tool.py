#!/usr/bin/env python3
"""
Themenneutrales Dependency-Graph-Steuerungswerkzeug für Buchprojekte.

Hält den roten Faden über lange Manuskripte hinweg konsistent (Sachbuch, Fachbuch,
Ratgeber oder Roman) — ideal für KI-gestütztes Schreiben und Lektorieren.

Befehle:
  python graph_tool.py render   [--graph book_graph.json] [--out DEPENDENCY_GRAPH.md]
      Erzeugt ein Markdown-Steuerungscockpit (Mermaid-Graph, Kapitel-/Wortbudget-Matrix,
      Metaphern-/Figuren-/Entscheidungs-Tabellen, Sperrliste) und prüft das Projekt.

  python graph_tool.py impact <NODE_ID> [--graph book_graph.json]
      Berechnet den mehrstufigen Blast-Radius (aufwärts & abwärts) einer geplanten
      Änderung an einem Kapitel, einer Figur/Metapher, einem Fallbeispiel oder Artefakt.

  python graph_tool.py validate [--graph book_graph.json]
      Prüft alle vorhandenen Kapitel und die Graph-Struktur auf:
        1. Verbotene Altlasten / Entwurfsreste (discarded.forbidden_terms)
        2. Anrede-Konsistenz ('Sie', 'Du' oder 'none' in metadata.salutation_mode)
        3. Einführungsreihenfolge (USES/EXTENDS vor INTRODUCES)
        4. Wortbudget-Abweichungen (metadata.word_budget_tolerance_pct)
"""

import argparse
import json
import os
import re
import sys
from collections import deque
from pathlib import Path


def load_graph(graph_path: Path) -> dict:
    with graph_path.open("r", encoding="utf-8") as f:
        return json.load(f)


def strip_code_blocks(text: str) -> str:
    """Entfernt Fenced Codeblocks und Inline-Code für reine Fließtext-Prüfungen."""
    no_fences = re.sub(r"```.*?```", "", text, flags=re.DOTALL)
    return re.sub(r"`[^`\n]+`", "", no_fences)


def get_blast_radius(graph: dict, start_id: str) -> list:
    nodes_by_id = {n["id"]: n for n in graph.get("nodes", [])}
    if start_id not in nodes_by_id:
        return []

    visited = set()
    queue = deque([(start_id, 0, "START")])
    impacts = []

    while queue:
        curr, depth, rel = queue.popleft()
        if curr in visited:
            continue
        visited.add(curr)
        if depth > 0:
            impacts.append((depth, curr, nodes_by_id[curr]["title"], rel))

        for e in graph.get("edges", []):
            note = f" ({e['note']})" if e.get("note") else ""
            if e["from"] == curr and e["to"] not in visited and e["to"] in nodes_by_id:
                queue.append((e["to"], depth + 1, f"--[{e['type']}]-->{note}"))
            elif e["to"] == curr and e["from"] not in visited and e["from"] in nodes_by_id:
                queue.append((e["from"], depth + 1, f"<--[{e['type']}]--{note}"))

    return impacts


def validate_project(graph: dict, base_dir: Path) -> tuple[list[str], list[str]]:
    """Gibt (errors, warnings) zurück."""
    errors: list[str] = []
    warnings: list[str] = []

    meta = graph.get("metadata", {})
    nodes = graph.get("nodes", [])
    edges = graph.get("edges", [])
    nodes_by_id = {n["id"]: n for n in nodes}

    chapters = [n for n in nodes if n.get("type") == "chapter"]
    discarded = [n for n in nodes if n.get("type") == "discarded"]
    chapter_order = {ch["id"]: idx for idx, ch in enumerate(chapters)}

    # 1. Graph-Integrität & Einführungsreihenfolge (INTRODUCES vor USES/EXTENDS)
    introduced_in: dict[str, list[int]] = {}
    for e in edges:
        src, dst, etype = e.get("from"), e.get("to"), e.get("type")
        if src not in nodes_by_id:
            errors.append(f"[GRAPH-FEHLER] Unbekannter Quellknoten '{src}' in Kante {src} -> {dst}.")
            continue
        if dst not in nodes_by_id:
            errors.append(f"[GRAPH-FEHLER] Unbekannter Zielknoten '{dst}' in Kante {src} -> {dst}.")
            continue
        if etype == "INTRODUCES" and src in chapter_order:
            introduced_in.setdefault(dst, []).append(chapter_order[src])

    for e in edges:
        src, dst, etype = e.get("from"), e.get("to"), e.get("type")
        if etype in ("USES", "EXTENDS") and src in chapter_order and dst in introduced_in:
            first_intro = min(introduced_in[dst])
            if chapter_order[src] < first_intro:
                intro_ch = chapters[first_intro]["id"]
                errors.append(
                    f"[REIHENFOLGE] {src} nutzt/erweitert '{dst}' ({etype}), "
                    f"aber '{dst}' wird erst später in {intro_ch} eingeführt!"
                )

    # 2. Kapiteldatei-Prüfungen
    salutation_mode = str(meta.get("salutation_mode", "none")).strip().lower()
    tolerance_pct = float(meta.get("word_budget_tolerance_pct", 25))

    du_pattern = re.compile(
        r"\b(du|dich|dir|dein|deine|deinem|deinen|deiner|deines)\b", re.IGNORECASE
    )
    sie_pattern = re.compile(r"(?<![.!?]\s)\b(Sie|Ihnen|Ihr|Ihre|Ihrem|Ihren|Ihrer|Ihres)\b")

    for ch in chapters:
        rel_file = ch.get("file", "")
        if not rel_file:
            continue
        fpath = base_dir / rel_file
        if not fpath.exists():
            continue

        text = fpath.read_text(encoding="utf-8")

        # 2a. Verbotene Altlasten (Sperrliste)
        for d in discarded:
            for term in d.get("forbidden_terms", []):
                if not term:
                    continue
                if re.search(re.escape(term), text, re.IGNORECASE):
                    errors.append(
                        f"[SPERRLISTE] {ch['id']} ({rel_file}): "
                        f"Verbotener Begriff '{term}' gefunden ({d['title']})."
                    )

        # 2b. Anrede-Konsistenz (nur im Fließtext ohne Codeblöcke)
        prose = strip_code_blocks(text)
        if salutation_mode == "sie":
            du_hits = du_pattern.findall(prose)
            if du_hits:
                uniq = sorted(set(m.lower() for m in du_hits))
                errors.append(
                    f"[ANREDE 'SIE'] {ch['id']} ({rel_file}): "
                    f"Informelle Anrede gefunden ({len(du_hits)}x): {', '.join(uniq)}."
                )
        elif salutation_mode == "du":
            sie_hits = sie_pattern.findall(prose)
            if sie_hits:
                uniq = sorted(set(sie_hits))
                warnings.append(
                    f"[ANREDE 'DU'] {ch['id']} ({rel_file}): "
                    f"Mögliche formelle Sie-Anrede gefunden ({len(sie_hits)}x): {', '.join(uniq)}."
                )

        # 2c. Wortbudget-Abweichung
        target_w = int(ch.get("target_words", 0) or 0)
        actual_w = len(text.split())
        if target_w > 0 and ch.get("status") in ("draft", "review", "final"):
            diff_pct = ((actual_w - target_w) / target_w) * 100.0
            if abs(diff_pct) > tolerance_pct:
                sign = "+" if diff_pct > 0 else ""
                warnings.append(
                    f"[WORTBUDGET] {ch['id']} ({rel_file}): "
                    f"{actual_w:,} Ist vs. {target_w:,} Ziel ({sign}{diff_pct:.0f} %)."
                )

    return errors, warnings


def render_markdown(graph: dict, base_dir: Path, out_path: Path) -> None:
    meta = graph.get("metadata", {})
    nodes = graph.get("nodes", [])
    edges = graph.get("edges", [])

    chapters = [n for n in nodes if n.get("type") == "chapter"]
    metaphors = [n for n in nodes if n.get("type") in ("metaphor", "concept")]
    artifacts = [
        n for n in nodes
        if n.get("type") in ("use_case", "character", "artifact", "decision", "technical_decision")
    ]
    discarded = [n for n in nodes if n.get("type") == "discarded"]

    salutation_label = meta.get("salutation_note") or meta.get("salutation_mode") or "none"
    target_total_meta = int(meta.get("target_word_count", 0) or 0)

    lines = [
        f"# Buch-Abhängigkeitsgraph & Steuerungs-Cockpit: „{meta.get('title', 'Buchprojekt')}“",
        "",
        f"**Untertitel:** *{meta.get('subtitle', '')}*  ",
        f"**Anrede:** `{salutation_label}`  ",
        f"**Version:** `{meta.get('version', '1.0.0')}` | **Stand:** `{meta.get('last_updated', '')}` | **Ziel-Wortbudget:** `{target_total_meta:,}` Wörter",
        "",
        "---",
        "",
        "## 1. Visueller Abhängigkeitsgraph (Mermaid)",
        "",
        "```mermaid",
        "flowchart TD",
        "  classDef chapter fill:#1e293b,stroke:#38bdf8,color:#f8fafc,stroke-width:2px;",
        "  classDef metaphor fill:#3b0764,stroke:#c084fc,color:#faf5ff,stroke-width:2px;",
        "  classDef case fill:#064e3b,stroke:#34d399,color:#ecfdf5,stroke-width:2px;",
        "  classDef artifact fill:#7c2d12,stroke:#fb923c,color:#fff7ed,stroke-width:2px;",
    ]

    for n in nodes:
        if n.get("type") == "discarded":
            continue
        label = n["title"].replace('"', "'")
        ntype = n.get("type", "")
        if ntype == "chapter":
            cls = "chapter"
        elif ntype in ("metaphor", "concept"):
            cls = "metaphor"
        elif ntype in ("use_case", "character"):
            cls = "case"
        else:
            cls = "artifact"
        lines.append(f'  {n["id"]}["{label}"]:::{cls}')

    for e in edges:
        lines.append(f'  {e["from"]} -->|"{e["type"]}"| {e["to"]}')

    lines.extend([
        "```",
        "",
        "---",
        "",
        "## 2. Kapitelplan, Wortbudget & Abhängigkeits-Matrix",
        "",
        "| ID | Kapitel | Teil | Ziel-Wörter | Ist-Wörter | Status | Führt ein (`INTRODUCES`) | Nutzt / Erweitert (`USES` / `EXTENDS` / `DEPENDS_ON`) |",
        "|---|---|---|---:|---:|---|---|---|",
    ])

    total_target = 0
    total_actual = 0
    for ch in chapters:
        cid = ch["id"]
        target_w = int(ch.get("target_words", 0) or 0)
        total_target += target_w

        actual_w = 0
        rel_file = ch.get("file", "")
        if rel_file:
            fpath = base_dir / rel_file
            if fpath.exists():
                actual_w = len(fpath.read_text(encoding="utf-8").split())
        total_actual += actual_w

        introduces = [
            f"`{e['to']}`"
            for e in edges
            if e["from"] == cid and e["type"] == "INTRODUCES"
        ]
        uses_extends = [
            f"`{e['to']}` ({e['type']})"
            for e in edges
            if e["from"] == cid and e["type"] in ("USES", "EXTENDS", "DEPENDS_ON")
        ]
        lines.append(
            f"| `{cid}` | **{ch['title']}** | {ch.get('part', '')} | "
            f"{target_w:,} | {actual_w:,} | `{ch.get('status', 'planned')}` | "
            f"{', '.join(introduces) or '—'} | {', '.join(uses_extends) or '—'} |"
        )

    lines.append(
        f"| **GESAMT** | **{len(chapters)} Kapitel** | — | **{total_target:,}** | **{total_actual:,}** | — | — | — |"
    )

    if metaphors:
        lines.extend([
            "",
            "---",
            "",
            "## 3. Tragende Konzepte & Metaphern (Einmal einführen, durchgehend nutzen)",
            "",
            "| ID | Konzept / Metapher | Eingeführt in | Weiterverwendet in | Verbindliche Regel |",
            "|---|---|---|---|---|",
        ])
        for m in metaphors:
            mid = m["id"]
            intro = [f"`{e['from']}`" for e in edges if e["to"] == mid and e["type"] == "INTRODUCES"]
            used = [f"`{e['from']}`" for e in edges if e["to"] == mid and e["type"] in ("USES", "EXTENDS")]
            lines.append(
                f"| `{mid}` | **{m['title']}** | {', '.join(intro) or '—'} | "
                f"{', '.join(used) or '—'} | {m.get('rule', '')} |"
            )

    if artifacts:
        lines.extend([
            "",
            "---",
            "",
            "## 4. Durchgehende Beispiele, Figuren, Artefakte & Entscheidungen",
            "",
            "| ID | Knoten | Typ | Betroffene Kapitel | Verbindliche Regel |",
            "|---|---|---|---|---|",
        ])
        for a in artifacts:
            aid = a["id"]
            chaps = [f"`{e['from']}` ({e['type']})" for e in edges if e["to"] == aid]
            lines.append(
                f"| `{aid}` | **{a['title']}** | `{a.get('type', '')}` | "
                f"{', '.join(chaps) or '—'} | {a.get('rule', '')} |"
            )

    if discarded:
        lines.extend([
            "",
            "---",
            "",
            "## 5. Sperrliste (Gestrichene Altlasten & Entwurfsreste — Automatische Prüfung)",
            "",
            "| ID | Altbestand / Kategorie | Verbotene Signalwörter | Regel |",
            "|---|---|---|---|",
        ])
        for d in discarded:
            terms = ", ".join(f"`{t}`" for t in d.get("forbidden_terms", []))
            lines.append(f"| `{d['id']}` | **{d['title']}** | {terms} | {d.get('rule', '')} |")

    out_path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"OK: {out_path.name} erzeugt ({len(nodes)} Knoten, {len(edges)} Kanten).")


def main() -> int:
    parser = argparse.ArgumentParser(description="Buch-Abhängigkeitsgraph: Render, Blast-Radius & Konsistenzprüfung")
    parser.add_argument("command", nargs="?", default="render", choices=["render", "impact", "validate"])
    parser.add_argument("node_id", nargs="?", help="Knoten-ID für 'impact' (z. B. CASE_HAUPTBEISPIEL oder CHAP_01)")
    parser.add_argument("--graph", default="book_graph.json", help="Pfad zur book_graph.json (Standard: book_graph.json)")
    parser.add_argument("--out", default="DEPENDENCY_GRAPH.md", help="Ziel-Markdown für 'render' (Standard: DEPENDENCY_GRAPH.md)")
    args = parser.parse_args()

    graph_path = Path(args.graph).resolve()
    if not graph_path.exists():
        print(f"FEHLER: Graph-Datei nicht gefunden: {graph_path}", file=sys.stderr)
        return 2

    base_dir = graph_path.parent
    out_path = Path(args.out)
    if not out_path.is_absolute():
        out_path = base_dir / out_path

    graph = load_graph(graph_path)

    if args.command == "impact":
        if not args.node_id:
            print("FEHLER: Bitte eine NODE_ID angeben, z. B.: python graph_tool.py impact CASE_HAUPTBEISPIEL", file=sys.stderr)
            return 2
        nodes_by_id = {n["id"]: n for n in graph.get("nodes", [])}
        if args.node_id not in nodes_by_id:
            print(f"Knoten '{args.node_id}' nicht gefunden. Verfügbare IDs:", ", ".join(sorted(nodes_by_id)))
            return 1
        impacts = get_blast_radius(graph, args.node_id)
        print(f"=== BLAST-RADIUS ANALYSE FÜR '{args.node_id}' ({nodes_by_id[args.node_id]['title']}) ===")
        if not impacts:
            print("  Keine verbundenen Knoten gefunden.")
        for depth, nid, title, rel in impacts:
            print(f"{'  ' * depth}[Tiefe {depth}] {nid} ({title}) {rel}")
        return 0

    if args.command == "render":
        render_markdown(graph, base_dir, out_path)

    errors, warnings = validate_project(graph, base_dir)
    if warnings:
        print("\nHINWEISE:")
        for w in warnings:
            print(" -", w)
    if errors:
        print("\nGEFUNDENE REGELVERSTÖSSE:")
        for err in errors:
            print(" -", err)
        return 1

    print("Validierung: OK (0 Regelverstöße).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
