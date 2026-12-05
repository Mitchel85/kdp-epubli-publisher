"""Generischer Amazon A+ Content Renderer (5 Module in exakten KDP-Maßen: 970x300 & 970x600 px).

Liest alle Texte, Farben und das Frontcover aus aplus_config.json (themenneutral!).
Erzeugt 5 KDP-konforme RGB-PNGs (je < 2 MB, ohne URLs/QR-Codes/Preise im Bild).

Aufruf:
  python build_aplus_template.py --config aplus_config.json
"""
import argparse
import base64
import html as htmllib
import json
import os
import shutil
import struct
import subprocess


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
    ap.add_argument("--config", required=True)
    args = ap.parse_args()

    cfg_path = os.path.abspath(args.config)
    root = os.path.dirname(cfg_path)
    cfg = json.load(open(cfg_path, "r", encoding="utf-8"))
    out_dir = os.path.join(root, cfg.get("out_dir", "build/aplus"))
    os.makedirs(out_dir, exist_ok=True)

    c = cfg.get("colors", {})
    primary = c.get("primary", "#0F766E")
    accent = c.get("accent", "#2DD4BF")
    dark = c.get("dark", "#0B1320")
    slate = c.get("slate", "#1E293B")

    cov_path = os.path.join(root, cfg["front_cover_jpg"])
    assert os.path.exists(cov_path), f"Frontcover fehlt: {cov_path}"
    cover_uri = b64_img(cov_path)

    base_css = '* { box-sizing: border-box; margin: 0; padding: 0; } body { font-family: "Segoe UI", system-ui, sans-serif; color: #0f172a; overflow: hidden; }'

    m1 = cfg["module1_hero"]
    pills_h = "".join(f'<div class="pill">{esc(p)}</div>' for p in m1["pills"])
    html_01 = f"""<!DOCTYPE html><html lang="de"><head><meta charset="UTF-8"><style>{base_css}
body {{ width:970px; height:300px; background:linear-gradient(125deg,{dark} 0%,{slate} 58%,{primary} 100%); color:#f8fafc; display:flex; align-items:center; gap:36px; padding:24px 44px; position:relative; }}
.bar {{ position:absolute; left:0; top:0; bottom:0; width:10px; background:{accent}; }}
.cov img {{ width:158px; height:238px; object-fit:cover; border-radius:6px; box-shadow:0 14px 32px rgba(0,0,0,0.55); }}
.k {{ display:inline-block; background:rgba(255,255,255,0.12); border:1px solid {accent}; color:#ccfbf1; font-size:12px; font-weight:700; letter-spacing:0.9px; text-transform:uppercase; padding:4px 12px; border-radius:999px; margin-bottom:12px; }}
h1 {{ font-size:27px; line-height:1.18; font-weight:800; margin-bottom:10px; }}
p {{ font-size:15.5px; line-height:1.44; color:#cbd5e1; margin-bottom:18px; max-width:670px; }}
.pills {{ display:flex; gap:8px; flex-wrap:wrap; }}
.pill {{ background:rgba(255,255,255,0.10); border:1px solid rgba(255,255,255,0.22); color:#f8fafc; font-size:12px; font-weight:700; padding:6px 12px; border-radius:7px; }}
</style></head><body><div class="bar"></div><div class="cov"><img src="{cover_uri}"/></div>
<div><div class="k">{esc(m1["kicker"])}</div><h1>{esc(m1["headline"])}</h1><p>{esc(m1["subline"])}</p><div class="pills">{pills_h}</div></div></body></html>"""

    m2 = cfg["module2_comparison"]
    ul = lambda items, ic: "".join(f'<li><span class="ic">{ic}</span><span>{esc(x)}</span></li>' for x in items)
    html_02 = f"""<!DOCTYPE html><html lang="de"><head><meta charset="UTF-8"><style>{base_css}
body {{ width:970px; height:600px; background:#f8fafc; padding:30px 36px; display:flex; flex-direction:column; justify-content:space-between; }}
.top {{ text-align:center; }} .k {{ font-size:12px; font-weight:800; text-transform:uppercase; letter-spacing:1px; color:{primary}; margin-bottom:5px; }}
h1 {{ font-size:26px; font-weight:800; margin-bottom:5px; }} .sub {{ font-size:14px; color:#475569; }}
.cols {{ display:grid; grid-template-columns:1fr 1fr 1.18fr; gap:18px; margin-top:20px; flex:1; }}
.col {{ background:#fff; border:1.5px solid #cbd5e1; border-radius:12px; padding:20px; display:flex; flex-direction:column; }}
.col.bad {{ border-top:6px solid #64748b; }} .col.warn {{ border-top:6px solid #d97706; }}
.col.good {{ border:2.5px solid {primary}; border-top:8px solid {primary}; background:linear-gradient(180deg,#f0fdfa 0%,#fff 40%); position:relative; }}
.badge {{ position:absolute; top:-14px; right:16px; background:{primary}; color:#fff; font-size:11px; font-weight:800; text-transform:uppercase; padding:4px 11px; border-radius:999px; }}
.col h2 {{ font-size:16.5px; font-weight:800; margin-bottom:4px; }} .tag {{ font-size:12.5px; font-weight:600; color:#64748b; margin-bottom:14px; }}
.good .tag {{ color:{primary}; }} .warn .tag {{ color:#b45309; }}
ul {{ list-style:none; display:flex; flex-direction:column; gap:11px; }} li {{ font-size:13.5px; line-height:1.4; color:#334155; display:flex; gap:9px; }}
.ic {{ width:20px; height:20px; border-radius:50%; flex-shrink:0; display:inline-flex; align-items:center; justify-content:center; font-size:11px; font-weight:800; }}
.bad .ic {{ background:#e2e8f0; color:#475569; }} .warn .ic {{ background:#fef3c7; color:#b45309; }} .good .ic {{ background:{primary}; color:#fff; }}
.foot {{ margin-top:16px; background:{slate}; color:#e2e8f0; border-radius:9px; padding:11px 18px; font-size:13px; text-align:center; }}
</style></head><body><div class="top"><div class="k">{esc(m2["kicker"])}</div><h1>{esc(m2["headline"])}</h1><div class="sub">{esc(m2["subline"])}</div></div>
<div class="cols">
  <div class="col bad"><h2>{esc(m2["col1_title"])}</h2><div class="tag">{esc(m2["col1_tag"])}</div><ul>{ul(m2["col1_items"], "–")}</ul></div>
  <div class="col warn"><h2>{esc(m2["col2_title"])}</h2><div class="tag">{esc(m2["col2_tag"])}</div><ul>{ul(m2["col2_items"], "!")}</ul></div>
  <div class="col good"><div class="badge">{esc(m2["col3_badge"])}</div><h2>{esc(m2["col3_title"])}</h2><div class="tag">{esc(m2["col3_tag"])}</div><ul>{ul(m2["col3_items"], "✓")}</ul></div>
</div><div class="foot">{esc(m2["footer"])}</div></body></html>"""

    m3 = cfg["module3_steps"]
    st_h = "".join(f'<div class="st"><div class="b">{esc(s["badge"])}</div><h3>{esc(s["title"])}</h3><p>{esc(s["desc"])}</p></div>' for s in m3["steps"])
    html_03 = f"""<!DOCTYPE html><html lang="de"><head><meta charset="UTF-8"><style>{base_css}
body {{ width:970px; height:600px; background:#fff; padding:32px 36px; display:flex; flex-direction:column; justify-content:space-between; }}
.top {{ text-align:center; }} .k {{ font-size:12px; font-weight:800; text-transform:uppercase; letter-spacing:1px; color:{primary}; margin-bottom:5px; }}
h1 {{ font-size:27px; font-weight:800; }}
.grid {{ display:grid; grid-template-columns:repeat(2,1fr); gap:16px; margin-top:22px; flex:1; }}
.st {{ background:#f8fafc; border:1.5px solid #cbd5e1; border-left:6px solid {primary}; border-radius:11px; padding:20px 22px; display:flex; flex-direction:column; justify-content:center; }}
.b {{ display:inline-block; align-self:flex-start; background:{slate}; color:#fff; font-size:11px; font-weight:800; padding:3px 9px; border-radius:5px; margin-bottom:8px; }}
.st h3 {{ font-size:17px; font-weight:800; margin-bottom:6px; }} .st p {{ font-size:13.8px; line-height:1.45; color:#475569; }}
.foot {{ margin-top:18px; background:{slate}; color:#e2e8f0; border-radius:9px; padding:12px 18px; font-size:13.5px; text-align:center; }}
</style></head><body><div class="top"><div class="k">{esc(m3["kicker"])}</div><h1>{esc(m3["headline"])}</h1></div>
<div class="grid">{st_h}</div><div class="foot">{esc(m3["footer"])}</div></body></html>"""

    m4 = cfg["module4_principles"]
    c4_h = "".join(f'<div class="card"><h3><span class="n">{i}</span>{esc(x["title"])}</h3><p>{esc(x["desc"])}</p></div>' for i, x in enumerate(m4["cards"], 1))
    html_04 = f"""<!DOCTYPE html><html lang="de"><head><meta charset="UTF-8"><style>{base_css}
body {{ width:970px; height:600px; background:#f8fafc; padding:28px 36px; display:flex; flex-direction:column; justify-content:space-between; }}
.top {{ text-align:center; }} .k {{ font-size:12px; font-weight:800; text-transform:uppercase; letter-spacing:1px; color:{primary}; margin-bottom:5px; }}
h1 {{ font-size:26px; font-weight:800; margin-bottom:4px; }} .sub {{ font-size:14px; color:#475569; }}
.grid {{ display:grid; grid-template-columns:repeat(3,1fr); gap:14px; margin-top:18px; }}
.card {{ background:#fff; border:1px solid #cbd5e1; border-top:4px solid {slate}; border-radius:10px; padding:15px 16px; }}
.card h3 {{ font-size:14.5px; font-weight:800; margin-bottom:6px; display:flex; align-items:center; gap:8px; }}
.n {{ width:24px; height:24px; border-radius:50%; background:{primary}; color:#fff; font-size:12px; font-weight:800; display:inline-flex; align-items:center; justify-content:center; flex-shrink:0; }}
.card p {{ font-size:12.8px; line-height:1.4; color:#475569; }}
.bonus {{ margin-top:18px; background:linear-gradient(135deg,{dark} 0%,{slate} 65%,{primary} 100%); color:#f8fafc; border-radius:12px; padding:16px 24px; display:flex; align-items:center; justify-content:space-between; gap:20px; }}
.bonus h2 {{ font-size:18px; font-weight:800; color:{accent}; margin-bottom:5px; }} .bonus p {{ font-size:13.5px; color:#e2e8f0; line-height:1.4; }}
.bb {{ background:rgba(255,255,255,0.10); border:1.5px solid {accent}; border-radius:10px; padding:12px 18px; text-align:center; min-width:170px; }}
.bb .big {{ font-size:20px; font-weight:800; color:{accent}; }} .bb .sm {{ font-size:11.5px; color:#e2e8f0; margin-top:3px; }}
</style></head><body><div class="top"><div class="k">{esc(m4["kicker"])}</div><h1>{esc(m4["headline"])}</h1><div class="sub">{esc(m4["subline"])}</div></div>
<div class="grid">{c4_h}</div><div class="bonus"><div><h2>{esc(m4["bonus_title"])}</h2><p>{esc(m4["bonus_desc"])}</p></div>
<div class="bb"><div class="big">{esc(m4["bonus_badge_big"])}</div><div class="sm">{esc(m4["bonus_badge_sm"])}</div></div></div></body></html>"""

    m5 = cfg["module5_audience_author"]
    t5_h = "".join(f'<div class="tile"><h3>{esc(x["title"])}</h3><p>{esc(x["desc"])}</p></div>' for x in m5["tiles"])
    ab_h = "".join(f'<div class="ab">{esc(x)}</div>' for x in m5["author_badges"])
    html_05 = f"""<!DOCTYPE html><html lang="de"><head><meta charset="UTF-8"><style>{base_css}
body {{ width:970px; height:600px; background:#fff; padding:28px 36px; display:flex; flex-direction:column; justify-content:space-between; }}
.top {{ text-align:center; }} .k {{ font-size:12px; font-weight:800; text-transform:uppercase; letter-spacing:1px; color:{primary}; margin-bottom:5px; }}
h1 {{ font-size:26px; font-weight:800; margin-bottom:4px; }} .sub {{ font-size:13.8px; color:#475569; }}
.grid {{ display:grid; grid-template-columns:repeat(2,1fr); gap:14px; margin-top:16px; }}
.tile {{ background:#f8fafc; border:1px solid #cbd5e1; border-left:5px solid {primary}; border-radius:10px; padding:14px 16px; }}
.tile h3 {{ font-size:14.5px; font-weight:800; margin-bottom:5px; }} .tile p {{ font-size:12.8px; line-height:1.42; color:#475569; }}
.nf {{ margin-top:12px; background:#f1f5f9; border:1px solid #cbd5e1; border-radius:8px; padding:9px 16px; font-size:12.6px; color:#334155; text-align:center; }}
.author {{ margin-top:14px; background:linear-gradient(135deg,{dark} 0%,{slate} 65%,{primary} 100%); color:#f8fafc; border-radius:12px; padding:18px 24px; display:flex; align-items:center; justify-content:space-between; gap:22px; }}
.ak {{ font-size:11px; font-weight:800; text-transform:uppercase; letter-spacing:1px; color:{accent}; margin-bottom:4px; }}
.author h2 {{ font-size:19px; font-weight:800; margin-bottom:5px; }} .author p {{ font-size:13px; line-height:1.44; color:#cbd5e1; }}
.abs {{ display:flex; flex-direction:column; gap:7px; flex-shrink:0; min-width:210px; }}
.ab {{ background:rgba(255,255,255,0.09); border:1px solid rgba(255,255,255,0.28); border-radius:7px; padding:6px 12px; font-size:11.8px; font-weight:700; text-align:center; }}
</style></head><body><div class="top"><div class="k">{esc(m5["kicker"])}</div><h1>{esc(m5["headline"])}</h1><div class="sub">{esc(m5["subline"])}</div></div>
<div class="grid">{t5_h}</div><div class="nf">{esc(m5["not_for"])}</div>
<div class="author"><div><div class="ak">Über den Autor</div><h2>{esc(m5["author_name"])}</h2><p>{esc(m5["author_bio"])}</p></div><div class="abs">{ab_h}</div></div></body></html>"""

    chrome = find_chrome()
    specs = [
        ("aplus_01_hero_banner.png", html_01, 970, 300),
        ("aplus_02_vergleich.png", html_02, 970, 600),
        ("aplus_03_aufbau.png", html_03, 970, 600),
        ("aplus_04_prinzipien.png", html_04, 970, 600),
        ("aplus_05_zielgruppe_autor.png", html_05, 970, 600),
    ]
    for fn, doc_h, w, h in specs:
        tmp = os.path.join(out_dir, "_" + fn.replace(".png", ".html"))
        out = os.path.join(out_dir, fn)
        open(tmp, "w", encoding="utf-8").write(doc_h)
        subprocess.run([chrome, "--headless=new", "--disable-gpu", "--no-sandbox", "--hide-scrollbars",
                        "--force-device-scale-factor=1", f"--window-size={w},{h}", f"--screenshot={out}",
                        "file:///" + tmp.replace("\\", "/")], check=True)
        pw, ph = struct.unpack(">II", open(out, "rb").read(24)[16:24])
        assert (pw, ph) == (w, h), f"Maßfehler {fn}: {(pw, ph)}"
        print(f"OK {out}: {pw}x{ph} px, {os.path.getsize(out):,} bytes")


if __name__ == "__main__":
    main()
