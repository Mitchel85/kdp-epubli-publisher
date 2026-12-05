"""Generischer LinkedIn-PDF-Karussell-Generator (5 Folien, 4:5 Hochformat 1080 x 1350 px).

Liest Inhalte direkt aus aplus_config.json (oder einer eigenen JSON mit demselben Schema)
und erzeugt eine sofort auf LinkedIn als Dokument hochladbare 5-Seiten-PDF.

Aufruf:
  python build_linkedin_carousel_template.py --config aplus_config.json --out build/LinkedIn_Karussell.pdf
"""
import argparse
import base64
import html as htmllib
import json
import os
import shutil
import subprocess
from pypdf import PdfReader

W_PX, H_PX = 1080, 1350
W_PT, H_PT = W_PX * 72.0 / 96.0, H_PX * 72.0 / 96.0


def find_chrome():
    for cand in [
        os.environ.get("CHROME_BIN", ""),
        r"C:\Program Files\Google\Chrome\Application\chrome.exe",
        r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
        "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
        shutil.which("google-chrome") or "",
        shutil.which("chromium") or "",
        shutil.which("msedge") or "",
    ]:
        if cand and os.path.exists(cand):
            return cand
    raise RuntimeError("Kein Chrome/Chromium gefunden. Bitte CHROME_BIN setzen.")


def b64_img(path):
    ext = os.path.splitext(path)[1].lower()
    mime = "image/jpeg" if ext in (".jpg", ".jpeg") else "image/png"
    return f"data:{mime};base64," + base64.b64encode(open(path, "rb").read()).decode("ascii")


def esc(s):
    return htmllib.escape(str(s))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--config", required=True, help="Pfad zur aplus_config.json")
    ap.add_argument("--out", required=True, help="Zielpfad für die Karussell-PDF")
    args = ap.parse_args()

    cfg_path = os.path.abspath(args.config)
    root = os.path.dirname(cfg_path)
    cfg = json.load(open(cfg_path, "r", encoding="utf-8"))
    out_pdf = os.path.abspath(args.out)
    os.makedirs(os.path.dirname(out_pdf), exist_ok=True)

    c = cfg.get("colors", {})
    primary = c.get("primary", "#0F766E")
    accent = c.get("accent", "#2DD4BF")
    dark = c.get("dark", "#0B1320")
    slate = c.get("slate", "#1E293B")
    cover_uri = b64_img(os.path.join(root, cfg["front_cover_jpg"]))

    m1, m2, m3, m4, m5 = (
        cfg["module1_hero"], cfg["module2_comparison"], cfg["module3_steps"],
        cfg["module4_principles"], cfg["module5_audience_author"]
    )

    css = f"""
@page {{ size: {W_PT:.2f}pt {H_PT:.2f}pt; margin: 0; }}
* {{ box-sizing: border-box; margin: 0; padding: 0; }}
html, body {{ width: {W_PX}px; font-family: "Segoe UI", system-ui, sans-serif; -webkit-print-color-adjust: exact; print-color-adjust: exact; }}
.slide {{ width: {W_PX}px; height: {H_PX}px; overflow: hidden; page-break-after: always; break-after: page; position: relative; display: flex; flex-direction: column; justify-content: space-between; padding: 64px 68px 54px; }}
.slide:last-child {{ page-break-after: auto; break-after: auto; }}
.bar {{ position: absolute; left: 0; right: 0; top: 0; height: 12px; background: linear-gradient(90deg, {primary}, {accent}); }}
.dark {{ background: linear-gradient(155deg, {dark} 0%, {slate} 58%, {primary} 100%); color: #f8fafc; }}
.light {{ background: #f8fafc; color: #0f172a; }}
.k {{ display: inline-block; align-self: flex-start; font-size: 18px; font-weight: 800; letter-spacing: 1.4px; text-transform: uppercase; padding: 8px 18px; border-radius: 999px; margin-bottom: 22px; }}
.dark .k {{ background: rgba(255,255,255,0.12); border: 1.5px solid {accent}; color: #ccfbf1; }}
.light .k {{ background: #ccfbf1; color: {primary}; }}
h1 {{ font-size: 52px; line-height: 1.14; font-weight: 800; }} .sub {{ font-size: 24px; line-height: 1.44; margin-top: 16px; }}
.dark .sub {{ color: #cbd5e1; }} .light .sub {{ color: #475569; }}
.foot {{ display: flex; justify-content: space-between; padding-top: 22px; margin-top: 20px; border-top: 1px solid rgba(148,163,184,0.3); font-size: 20px; font-weight: 600; }}
.dark .foot {{ color: #94a3b8; }} .light .foot {{ color: #64748b; }} .sw {{ color: {primary}; font-weight: 800; }} .dark .sw {{ color: {accent}; }}
.mid1 {{ display: flex; align-items: center; gap: 40px; flex: 1; margin-top: 28px; }}
.pts {{ flex: 1; display: flex; flex-direction: column; gap: 18px; }}
.pt {{ background: rgba(255,255,255,0.07); border-left: 6px solid {accent}; border-radius: 14px; padding: 20px 24px; font-size: 23px; font-weight: 700; color: #fff; }}
.cov img {{ width: 320px; border-radius: 10px; box-shadow: 0 24px 50px rgba(0,0,0,0.55); }}
.grid2 {{ display: grid; grid-template-columns: 1fr 1fr; gap: 22px; flex: 1; margin-top: 26px; align-content: center; }}
.card {{ background: #fff; border: 1.5px solid #cbd5e1; border-top: 6px solid {slate}; border-radius: 16px; padding: 26px; }}
.card h3 {{ font-size: 24px; font-weight: 800; margin-bottom: 10px; color: #0f172a; }} .card p {{ font-size: 20px; line-height: 1.42; color: #475569; }}
.cmp {{ display: flex; flex-direction: column; gap: 20px; flex: 1; justify-content: center; margin-top: 20px; }}
.cmp-top {{ display: grid; grid-template-columns: 1fr 1fr; gap: 20px; }}
.box {{ background: #fff; border: 1.5px solid #cbd5e1; border-radius: 16px; padding: 26px; }}
.box.good {{ border: 3px solid {primary}; border-top: 10px solid {primary}; background: #f0fdfa; }}
.box h2 {{ font-size: 26px; font-weight: 800; margin-bottom: 12px; }}
.box ul {{ list-style: none; display: flex; flex-direction: column; gap: 10px; }} .box li {{ font-size: 20px; color: #334155; }}
"""

    s1 = f"""<section class="slide dark"><div class="bar"></div><div><div class="k">{esc(m1["kicker"])}</div><h1>{esc(m1["headline"])}</h1><p class="sub">{esc(m1["subline"])}</p></div>
<div class="mid1"><div class="pts">{"".join(f'<div class="pt">✓ {esc(p)}</div>' for p in m1["pills"])}</div><div class="cov"><img src="{cover_uri}"/></div></div>
<div class="foot"><span>{esc(m5["author_name"])}</span><span class="sw">1 / 5 · Wischen →</span></div></section>"""

    s2 = f"""<section class="slide light"><div class="bar"></div><div><div class="k">{esc(m2["kicker"])}</div><h1>{esc(m2["headline"])}</h1><p class="sub">{esc(m2["subline"])}</p></div>
<div class="cmp"><div class="cmp-top">
  <div class="box"><h2>{esc(m2["col1_title"])}</h2><ul>{"".join(f"<li>– {esc(x)}</li>" for x in m2["col1_items"])}</ul></div>
  <div class="box"><h2>{esc(m2["col2_title"])}</h2><ul>{"".join(f"<li>! {esc(x)}</li>" for x in m2["col2_items"])}</ul></div>
</div><div class="box good"><h2>{esc(m2["col3_title"])}</h2><ul>{"".join(f"<li>✓ {esc(x)}</li>" for x in m2["col3_items"])}</ul></div></div>
<div class="foot"><span>{esc(m2["footer"])}</span><span class="sw">2 / 5 · Wischen →</span></div></section>"""

    s3 = f"""<section class="slide light"><div class="bar"></div><div><div class="k">{esc(m3["kicker"])}</div><h1>{esc(m3["headline"])}</h1></div>
<div class="grid2">{"".join(f'<div class="card"><h3>{esc(x["badge"])}: {esc(x["title"])}</h3><p>{esc(x["desc"])}</p></div>' for x in m3["steps"])}</div>
<div class="foot"><span>{esc(m3["footer"])}</span><span class="sw">3 / 5 · Wischen →</span></div></section>"""

    s4 = f"""<section class="slide light"><div class="bar"></div><div><div class="k">{esc(m4["kicker"])}</div><h1>{esc(m4["headline"])}</h1><p class="sub">{esc(m4["subline"])}</p></div>
<div class="grid2">{"".join(f'<div class="card"><h3>{i}. {esc(x["title"])}</h3><p>{esc(x["desc"])}</p></div>' for i, x in enumerate(m4["cards"], 1))}</div>
<div class="foot"><span>{esc(m4["bonus_title"])}</span><span class="sw">4 / 5 · Wischen →</span></div></section>"""

    s5 = f"""<section class="slide dark"><div class="bar"></div><div><div class="k">{esc(m5["kicker"])}</div><h1>{esc(m5["headline"])}</h1><p class="sub">{esc(m5["subline"])}</p></div>
<div class="mid1"><div class="cov"><img src="{cover_uri}"/></div><div class="pts">{"".join(f'<div class="pt">{esc(x["title"])}: {esc(x["desc"])}</div>' for x in m5["tiles"])}</div></div>
<div class="foot"><span>{esc(m5["author_name"])}</span><span class="sw">5 / 5 · Link im 1. Kommentar ↓</span></div></section>"""

    tmp = out_pdf.replace(".pdf", "_tmp.html")
    open(tmp, "w", encoding="utf-8").write(f'<!DOCTYPE html><html lang="de"><head><meta charset="UTF-8"><style>{css}</style></head><body>{s1}{s2}{s3}{s4}{s5}</body></html>')
    chrome = find_chrome()
    subprocess.run([chrome, "--headless=new", "--disable-gpu", "--no-sandbox", "--no-pdf-header-footer",
                    f"--print-to-pdf={out_pdf}", "file:///" + tmp.replace("\\", "/")], check=True)
    rd = PdfReader(out_pdf)
    print(f"OK LinkedIn-Karussell: {out_pdf} ({len(rd.pages)} Seiten, {os.path.getsize(out_pdf):,} bytes)")


if __name__ == "__main__":
    main()
