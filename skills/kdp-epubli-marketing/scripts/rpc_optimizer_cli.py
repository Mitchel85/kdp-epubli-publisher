#!/usr/bin/env python3
"""
Deterministischer RPC-, Break-even-ACOS-, TACoS- & Bid-Down-Rechner für Amazon KDP Ads.

Kein KI-Aufruf, 100 % Python-Stdlib — rechnet exakt:
  1. Modus `calc`: Break-even-ACOS, Max-CPC = Tantieme * CVR (für 5–15 % CVR),
     Placement-Multiplier-Effektivgebot (inkl. Warnung vor Up-and-Down!) & TACoS.
  2. Modus `analyze`: Liest eine Amazon-Ads-Keyword- oder Suchbegriffs-CSV ein und
     erzeugt deterministische Empfehlungen:
       - 25-%-Bid-Down statt Reflex-Negativ (ab --min-clicks-biddown Klicks ohne Kauf)
       - Negativ-Sperrung erst bei offensichtlichem Rauschen oder >= --min-clicks-neg Klicks
       - SKC-Harvester-Vorschläge bei hoher CTR / Verkäufen

Beispiele:
  python rpc_optimizer_cli.py calc --price 19.99 --royalty 8.40 --base-bid 0.15 --tos-pct 350 --ad-spend 12.50 --total-sales 99.95
  python rpc_optimizer_cli.py analyze --csv targets.csv --price 19.99 --royalty 8.40
"""

import argparse
import csv
import re
import sys
from pathlib import Path


def _num(val) -> float:
    if val is None:
        return 0.0
    s = re.sub(r"[^\d,.\-]", "", str(val).strip())
    if not s:
        return 0.0
    if "," in s and "." in s:
        s = s.replace(".", "").replace(",", ".") if s.rfind(",") > s.rfind(".") else s.replace(",", "")
    elif "," in s:
        s = s.replace(",", ".")
    try:
        return float(s)
    except ValueError:
        return 0.0


def cmd_calc(args) -> int:
    be_acos = (args.royalty / args.price) * 100.0 if args.price > 0 else 0.0
    print("=== AMAZON KDP ADS — DETERMINISTISCHER RPC- & TACoS-RECHNER ===")
    print(f"Bruttopreis:     {args.price:.2f} | KDP-Tantieme: {args.royalty:.2f}")
    print(f"Break-even-ACOS: {be_acos:.1f} %")
    print("\nMax-CPC nach erwarteter Conversion-Rate (Formel: Tantieme x CVR):")
    for cvr in (0.05, 0.08, 0.10, 0.12, 0.15):
        print(f"  CVR {cvr*100:4.0f} % ({1/cvr:4.1f} Klicks/Kauf) -> Max-CPC = {args.royalty * cvr:.2f}")

    if args.base_bid > 0:
        eff_down_only = args.base_bid * (1.0 + args.tos_pct / 100.0)
        eff_up_down = eff_down_only * 2.0
        print(f"\nPlacement-Multiplier-Check (Basisgebot {args.base_bid:.2f}, Top-of-Search +{args.tos_pct:.0f} %):")
        print(f"  Bei 'Nur senken' / 'Feste Gebote':  effektiv {eff_down_only:.2f} oben | {args.base_bid:.2f} Produktseiten")
        print(f"  WARNUNG bei 'Erhöhen & senken':     bis zu   {eff_up_down:.2f} oben (NIEMALS mit hohem ToS kombinieren!)")

    if args.total_sales > 0 and args.ad_spend >= 0:
        tacos = (args.ad_spend / args.total_sales) * 100.0
        print(f"\nEchter Brutto-TACoS: {args.ad_spend:.2f} / {args.total_sales:.2f} = {tacos:.1f} %")
    return 0


def cmd_analyze(args) -> int:
    path = Path(args.csv)
    if not path.exists():
        print(f"FEHLER: CSV-Datei nicht gefunden: {path}", file=sys.stderr)
        return 2

    text = path.read_text(encoding="utf-8-sig", errors="replace")
    lines = text.splitlines()
    if not lines:
        print("FEHLER: Leere CSV-Datei.", file=sys.stderr)
        return 2
    delim = ";" if lines[0].count(";") > lines[0].count(",") else ","
    rows = list(csv.DictReader(lines, delimiter=delim))

    max_cpc_warm = args.royalty * 0.12
    print(f"=== DETERMINISTISCHE ADS-AUSWERTUNG ({len(rows)} Zeilen, Max-CPC@12%={max_cpc_warm:.2f}) ===")
    recs = 0

    for r in rows:
        kw = (r.get("Keyword") or r.get("Keyword-Text") or r.get("Suchbegriff") or r.get("Search Term") or r.get("Target") or "").strip()
        if not kw:
            continue
        imp = int(round(_num(r.get("Impressions") or r.get("Impressionen") or r.get("Imp."))))
        clicks = int(round(_num(r.get("Clicks") or r.get("Klicks"))))
        spend = _num(r.get("Spend") or r.get("Ausgaben"))
        orders = int(round(_num(r.get("Orders") or r.get("Bestellungen") or r.get("Käufe"))))
        bid = _num(r.get("Bid") or r.get("Gebot")) or (spend / clicks if clicks else 0.0)
        ctr = (clicks / imp * 100.0) if imp > 0 else 0.0
        cpc = (spend / clicks) if clicks > 0 else 0.0

        if orders == 0 and clicks >= args.min_clicks_neg:
            print(f"  [NEGATIV PRÜFEN] '{kw}': {clicks} Klicks, 0 Käufe, Spend {spend:.2f} (CPC {cpc:.2f})")
            recs += 1
        elif orders == 0 and clicks >= args.min_clicks_biddown:
            new_bid = max(args.min_bid, round(bid * 0.75, 2))
            print(f"  [BID-DOWN -25%]  '{kw}': {clicks} Klicks, 0 Käufe -> Gebot {bid:.2f} auf {new_bid:.2f} senken (statt Reflex-Negativ!)")
            recs += 1
        elif orders >= 2 or (clicks >= 4 and ctr >= 2.5):
            print(f"  [SKC-KANDIDAT]   '{kw}': {clicks} Klicks, {orders} Käufe, CTR {ctr:.1f} % -> eigene SKC mit Placement-Multiplier prüfen!")
            recs += 1

    if recs == 0:
        print("  Aktuell keine Schwellenwerte gerissen — weiter Daten sammeln (mind. 7–10 Tage).")
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description="Deterministischer KDP-Ads-Rechner & CSV-Auswerter")
    sub = ap.add_subparsers(dest="cmd", required=True)

    p_calc = sub.add_parser("calc", help="Break-even-ACOS, Max-CPC, Placement-Multiplier & TACoS berechnen")
    p_calc.add_argument("--price", type=float, required=True, help="Brutto-Verkaufspreis")
    p_calc.add_argument("--royalty", type=float, required=True, help="KDP-Tantieme pro Buch")
    p_calc.add_argument("--base-bid", type=float, default=0.0, help="Optionales Basisgebot für Placement-Check")
    p_calc.add_argument("--tos-pct", type=float, default=0.0, help="Optionaler Top-of-Search-Zuschlag in Prozent (z. B. 300)")
    p_calc.add_argument("--ad-spend", type=float, default=-1.0, help="Optionale Werbeausgaben für TACoS")
    p_calc.add_argument("--total-sales", type=float, default=0.0, help="Optionaler Gesamt-Buchumsatz (Ads + Organisch) für TACoS")

    p_an = sub.add_parser("analyze", help="Keyword- oder Suchbegriffs-CSV deterministisch auswerten")
    p_an.add_argument("--csv", required=True, help="Pfad zur CSV-Datei")
    p_an.add_argument("--price", type=float, required=True, help="Brutto-Verkaufspreis")
    p_an.add_argument("--royalty", type=float, required=True, help="KDP-Tantieme pro Buch")
    p_an.add_argument("--min-clicks-biddown", type=int, default=12, help="Schwelle für -25%%-Bid-Down (Standard: 12)")
    p_an.add_argument("--min-clicks-neg", type=int, default=22, help="Schwelle für Negativ-Prüfung (Standard: 22)")
    p_an.add_argument("--min-bid", type=float, default=0.12, help="Untergrenze für Bid-Down (Standard: 0.12)")

    args = ap.parse_args()
    return cmd_calc(args) if args.cmd == "calc" else cmd_analyze(args)


if __name__ == "__main__":
    raise SystemExit(main())
