#!/usr/bin/env python3
"""
Themenneutraler, kostenloser Keyword- & Autocomplete-Scanner für Amazon KDP (DE & US).

Fragt objektiv die öffentliche Amazon-Bücher-Suchleiste (stripbooks) sowie Google Suggest ab,
um echte Buchkäufer-Suchbegriffe, Long-Tail-Chancen und Autocomplete-Störwörter
(für Negative Keywords) zu finden — 100 % Python-Stdlib, 0 € Toolkosten.

Beispiele:
  python keyword_research.py --market DE --seeds "kaffee brühen,handfilter,barista buch"
  python keyword_research.py --market US --seeds "coffee brewing,pour over coffee,barista guide"
  python keyword_research.py --market DE --seeds "projektmanagement,zeitmanagement" --out keywords_de.md
"""

import argparse
import json
import re
import sys
import time
import urllib.parse
import urllib.request
from pathlib import Path


NOISE_HINTS = re.compile(
    r"\b(kinder|children|kids|senioren|seniors|spielzeug|toy|lego|geschenk|scanner|"
    r"thriller|roman|novel|fiction|coloring|pajama|board books|kalender|tasse|kostüm)\b",
    re.IGNORECASE,
)


def amazon_books_suggest(prefix: str, market: str = "DE") -> list[str]:
    if market.upper() == "DE":
        url = "https://completion.amazon.de/api/2017/suggestions?" + urllib.parse.urlencode(
            {"mid": "A1PA6795UKMFR9", "alias": "stripbooks", "prefix": prefix, "limit": 10}
        )
    else:
        url = "https://completion.amazon.com/api/2017/suggestions?" + urllib.parse.urlencode(
            {"mid": "ATVPDKIKX0DER", "alias": "stripbooks", "prefix": prefix, "limit": 10}
        )
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    try:
        with urllib.request.urlopen(req, timeout=8) as r:
            data = json.loads(r.read().decode("utf-8"))
            return [s["value"].strip() for s in data.get("suggestions", []) if s.get("value")]
    except Exception as exc:
        return [f"[FEHLER: {exc}]"]


def google_suggest(query: str, market: str = "DE") -> list[str]:
    hl, gl = ("de", "de") if market.upper() == "DE" else ("en", "us")
    url = "https://suggestqueries.google.com/complete/search?" + urllib.parse.urlencode(
        {"client": "firefox", "hl": hl, "gl": gl, "q": query}
    )
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    try:
        with urllib.request.urlopen(req, timeout=8) as r:
            data = json.loads(r.read().decode("utf-8"))
            return [str(x).strip() for x in (data[1] if len(data) > 1 else [])[:8]]
    except Exception as exc:
        return [f"[FEHLER: {exc}]"]


def run_research(seeds: list[str], market: str, include_google: bool = True) -> dict:
    market = market.upper()
    amz_results: dict[str, list[str]] = {}
    google_results: dict[str, list[str]] = {}
    noise_candidates: set[str] = set()
    buyer_keywords: list[str] = []
    seen_kw: set[str] = set()

    for seed in seeds:
        s = seed.strip()
        if not s:
            continue
        amz = amazon_books_suggest(s, market)
        amz_results[s] = amz
        for item in amz:
            if item.startswith("[FEHLER:"):
                continue
            low = item.lower()
            if NOISE_HINTS.search(item):
                noise_candidates.add(item)
            elif low not in seen_kw:
                seen_kw.add(low)
                buyer_keywords.append(item)
        time.sleep(0.1)

        if include_google:
            suffix = " buch" if market == "DE" and "buch" not in s.lower() else (" book" if market == "US" and "book" not in s.lower() else "")
            g = google_suggest(s + suffix, market)
            google_results[s + suffix] = g
            time.sleep(0.1)

    return {
        "market": market,
        "amazon_books": amz_results,
        "google_suggest": google_results,
        "buyer_keywords": buyer_keywords,
        "noise_candidates": sorted(noise_candidates),
    }


def format_markdown(res: dict) -> str:
    lines = [
        f"# Objektive Keyword- & Autocomplete-Analyse ({res['market']})",
        "",
        "## 1. Amazon-Bücher-Suchvorschläge (`stripbooks`)",
        "",
        "| Seed | Amazon-Vorschläge |",
        "|---|---|",
    ]
    for seed, sugs in res["amazon_books"].items():
        lines.append(f"| `{seed}` | {', '.join(f'`{x}`' for x in sugs) or '*(keine)*'} |")

    if res["google_suggest"]:
        lines.extend(["", "## 2. Google Suggest (Buch-Intent)", "", "| Suchanfrage | Vorschläge |", "|---|---|"])
        for q, sugs in res["google_suggest"].items():
            lines.append(f"| `{q}` | {', '.join(f'`{x}`' for x in sugs) or '*(keine)*'} |")

    lines.extend([
        "",
        "## 3. Relevante Käufer-Keywords (für 7 Backend-Felder & Ads)",
        "",
        ", ".join(f"`{k}`" for k in res["buyer_keywords"]) or "*(keine)*",
        "",
        "## 4. Erkannte Störwörter / Autocomplete-Fallen (für Negative Wortgruppe prüfen!)",
        "",
        ", ".join(f"`{n}`" for n in res["noise_candidates"]) or "*(keine auffälligen Störwörter erkannt)*",
    ])
    return "\n".join(lines) + "\n"


def main() -> int:
    ap = argparse.ArgumentParser(description="Objektiver Amazon-Books- & Google-Keyword-Scanner (DE/US)")
    ap.add_argument("--market", choices=("DE", "US"), default="DE")
    ap.add_argument("--seeds", required=True, help="Kommagetrennte Startbegriffe, z. B. 'kaffee brühen,handfilter'")
    ap.add_argument("--no-google", action="store_true", help="Nur Amazon Books Autocomplete abfragen")
    ap.add_argument("--out", default="", help="Optionaler Pfad für Markdown-Ausgabe")
    args = ap.parse_args()

    seeds = [x.strip() for x in args.seeds.split(",") if x.strip()]
    if not seeds:
        print("FEHLER: Mindestens einen Seed über --seeds angeben.", file=sys.stderr)
        return 2

    res = run_research(seeds, args.market, include_google=not args.no_google)
    md = format_markdown(res)
    if args.out:
        Path(args.out).write_text(md, encoding="utf-8")
        print(f"OK: Bericht gespeichert unter {args.out} ({len(res['buyer_keywords'])} Keywords, {len(res['noise_candidates'])} Störwörter).")
    else:
        print(md)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
