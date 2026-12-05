"""Fügt alle Markdown-Kapitel aus chapters_dir alphabetisch zu einem Gesamtmanuskript zusammen.

Aufruf:
  python build_manuscript.py --config book_config.json
"""
import argparse
import glob
import json
import os


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--config", required=True, help="Pfad zur book_config.json")
    args = ap.parse_args()

    cfg_path = os.path.abspath(args.config)
    root = os.path.dirname(cfg_path)
    cfg = json.load(open(cfg_path, "r", encoding="utf-8"))

    ch_dir = os.path.join(root, cfg.get("chapters_dir", "kapitel"))
    out_dir = os.path.join(root, cfg.get("build_dir", "build"))
    os.makedirs(out_dir, exist_ok=True)

    files = sorted(glob.glob(os.path.join(ch_dir, "*.md")))
    assert files, f"Keine Markdown-Dateien in {ch_dir} gefunden."

    parts = []
    for p in files:
        text = open(p, "r", encoding="utf-8").read().strip()
        if text:
            parts.append(text)

    combined = "\n\n---\n\n".join(parts) + "\n"
    out_md = os.path.join(out_dir, f"{cfg['slug']}_GESAMTMANUSKRIPT.md")
    with open(out_md, "w", encoding="utf-8") as f:
        f.write(combined)

    words = len(combined.split())
    print(f"OK Gesamtmanuskript: {out_md} ({words:,} Wörter aus {len(files)} Dateien)")


if __name__ == "__main__":
    main()
