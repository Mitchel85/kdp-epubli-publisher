"""Generischer Wraparound-Umschlag-Generator für KDP Taschenbuch, KDP Hardcover & epubli DIN A5.

Modi:
  1. kdp_paperback : 6 x 9 in, 0.125 in Beschnitt, Barcode unten RECHTS (2.0 x 1.2 in frei)
  2. kdp_hardcover : Exakte Maße aus KDP Cover Calculator (--width-in, --height-in, --spine-in, Wrap 0.591 in)
  3. epubli_a5     : DIN A5 (148 x 210 mm), 3 mm Beschnitt, Barcode unten LINKS (52 x 32 mm frei)

Aufruf:
  python build_wraparound_cover.py --config book_config.json --mode kdp_paperback --pdf build/mein_buch_KDP_PRINT.pdf
  python build_wraparound_cover.py --config book_config.json --mode kdp_paperback --pages 171
  python build_wraparound_cover.py --config book_config.json --mode kdp_hardcover --width-in 14.151 --height-in 10.417 --spine-in 0.576
  python build_wraparound_cover.py --config book_config.json --mode epubli_a5 --width-mm 313 --height-mm 216 --spine-mm 11
"""
import argparse
import base64
import html as htmllib
import json
import os
import shutil
import subprocess
from pypdf import PdfReader, PdfWriter
from pypdf.generic import RectangleObject

PT_PER_IN = 72.0
PT_PER_MM = 72.0 / 25.4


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
    with open(path, "rb") as f:
        return f"data:{mime};base64," + base64.b64encode(f.read()).decode("ascii")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--config", required=True)
    ap.add_argument("--mode", choices=("kdp_paperback", "kdp_hardcover", "epubli_a5"), required=True)
    ap.add_argument("--pdf", default="", help="Finale Druck-PDF: liest EXACT_PAGES direkt per pypdf aus (empfohlen für kdp_paperback)")
    ap.add_argument("--pages", type=int, default=0, help="Manuelle Seitenzahl (Fallback für kdp_paperback, falls --pdf nicht übergeben wird)")
    ap.add_argument("--paper", choices=("white", "cream"), default="white")
    ap.add_argument("--width-in", type=float, default=0.0)
    ap.add_argument("--height-in", type=float, default=0.0)
    ap.add_argument("--spine-in", type=float, default=0.0)
    ap.add_argument("--width-mm", type=float, default=0.0)
    ap.add_argument("--height-mm", type=float, default=0.0)
    ap.add_argument("--spine-mm", type=float, default=0.0)
    args = ap.parse_args()

    cfg_path = os.path.abspath(args.config)
    root = os.path.dirname(cfg_path)
    cfg = json.load(open(cfg_path, "r", encoding="utf-8"))
    colors = cfg.get("colors", {})
    bc = cfg.get("back_cover", {})
    out_dir = os.path.join(root, cfg.get("build_dir", "build"))
    os.makedirs(out_dir, exist_ok=True)

    front_path = os.path.join(root, cfg["front_cover_jpg"])
    assert os.path.exists(front_path), f"Frontcover fehlt: {front_path}"
    cover_uri = b64_img(front_path)
    qr_uri = ""
    if cfg.get("qr_png"):
        qp = os.path.join(root, cfg["qr_png"])
        if os.path.exists(qp):
            qr_uri = b64_img(qp)

    # Geometrie in pt berechnen
    if args.mode == "kdp_paperback":
        exact_pages = args.pages
        if args.pdf:
            pdf_path = args.pdf if os.path.isabs(args.pdf) else os.path.join(root, args.pdf)
            assert os.path.exists(pdf_path), f"Druck-PDF nicht gefunden: {pdf_path}"
            pdf_pages = len(PdfReader(pdf_path).pages)
            if args.pages > 0 and args.pages != pdf_pages:
                print(f"WARNUNG: --pages ({args.pages}) weicht von PDF-Seitenzahl ({pdf_pages}) ab — verwende {pdf_pages} aus {os.path.basename(pdf_path)}!")
            exact_pages = pdf_pages
            print(f"EXACT_PAGES aus Druck-PDF gelesen: {exact_pages} ({os.path.basename(pdf_path)})")
        assert exact_pages > 0, "Bitte --pdf <druck.pdf> (empfohlen) oder --pages <N> für kdp_paperback übergeben."
        pages_even = exact_pages + (exact_pages % 2)
        per_page = 0.002252 if args.paper == "white" else 0.0025
        spine_in = pages_even * per_page
        W = (0.125 + 6.0 + spine_in + 6.0 + 0.125) * PT_PER_IN
        H = 9.25 * PT_PER_IN
        SW = spine_in * PT_PER_IN
        BW = FW = (W - SW) / 2.0
        edge_pad = 0.125 * PT_PER_IN
        barcode_left = False
        show_spine = pages_even >= 80
        front_fit = "cover"
        front_pad = "0"
        out_name = f"{cfg['slug']}_KDP_Taschenbuch_Umschlag.pdf"
    elif args.mode == "kdp_hardcover":
        assert args.width_in > 0 and args.height_in > 0 and args.spine_in > 0, \
            "Bitte exakte Werte aus dem KDP Cover Calculator übergeben (--width-in, --height-in, --spine-in)."
        W = args.width_in * PT_PER_IN
        H = args.height_in * PT_PER_IN
        SW = args.spine_in * PT_PER_IN
        BW = FW = (W - SW) / 2.0
        edge_pad = 0.591 * PT_PER_IN
        barcode_left = False
        show_spine = True
        # Artwork zentriert auf der Vorderpappe, 0.591 in Wrap bleibt nahtloser Hintergrundverlauf
        front_fit = "contain"
        front_pad = f"{edge_pad:.2f}pt {edge_pad + 2.0:.2f}pt {edge_pad + 2.0:.2f}pt {0.06 * PT_PER_IN:.2f}pt"
        out_name = f"{cfg['slug']}_KDP_Hardcover_Umschlag.pdf"
    else:  # epubli_a5
        assert args.width_mm > 0 and args.height_mm > 0 and args.spine_mm > 0, \
            "Bitte exakte epubli-Werte übergeben (--width-mm, --height-mm, --spine-mm)."
        W = args.width_mm * PT_PER_MM
        H = args.height_mm * PT_PER_MM
        SW = args.spine_mm * PT_PER_MM
        BW = FW = (W - SW) / 2.0
        edge_pad = 3.0 * PT_PER_MM
        barcode_left = True
        show_spine = args.spine_mm >= 6.0
        front_fit = "cover"
        front_pad = f"{edge_pad:.2f}pt {edge_pad + 2.0:.2f}pt {edge_pad + 2.0:.2f}pt 0"
        out_name = f"{cfg['slug']}_EPUBLI_A5_Umschlag.pdf"

    W2, H2 = W + 2.0, H + 2.0
    pad_out = edge_pad + 32.0
    pad_top = edge_pad + 34.0
    pad_bottom = edge_pad + 24.0 + 2.0
    pad_spine = 30.0 if args.mode != "kdp_paperback" else 18.0
    spine_font = max(7.0, min(11.5, (SW - 9.0) * 0.55))

    accent = colors.get("accent", "#2DD4BF")
    primary = colors.get("primary", "#0F766E")
    bg_l = colors.get("cover_bg_left", "#111D2B")
    bg_r = colors.get("cover_bg_right", "#253746")

    paras_html = "".join(f"<p>{htmllib.escape(p)}</p>" for p in bc.get("paragraphs", []))
    bullets_html = "".join(f"<li>{htmllib.escape(b)}</li>" for b in bc.get("bullets", []))
    closing_html = f"<p>{htmllib.escape(bc['closing'])}</p>" if bc.get("closing") else ""
    bonus_html = f'<div class="bonus">{htmllib.escape(bc["bonus_box"])}</div>' if bc.get("bonus_box") else ""
    qr_html = f'<div class="qr"><img src="{qr_uri}" alt="QR" /></div>' if qr_uri else ""
    bio_html = f'<div class="bio"><strong>{htmllib.escape(cfg["author"])}</strong>{htmllib.escape(bc.get("author_bio", ""))}</div>'
    author_block = f'<div class="author-qr">{qr_html}{bio_html}</div>'
    barcode_block = '<div class="barcode"></div>'
    bottom_inner = (barcode_block + author_block) if barcode_left else (author_block + barcode_block)
    spine_html = (
        f'<div class="spine-text"><span class="st">{htmllib.escape(cfg["title"].upper())}</span>'
        f'<span class="sd">•</span><span class="sa">{htmllib.escape(cfg["author"])}</span></div>'
    ) if show_spine else ""

    doc_html = f"""<!DOCTYPE html><html lang="de"><head><meta charset="UTF-8"><style>
@page {{ size: {W2:.3f}pt {H2:.3f}pt; margin: 0; }}
* {{ box-sizing: border-box; margin: 0; padding: 0; }}
html, body {{ width: {W2:.3f}pt; height: {H2:.3f}pt; overflow: hidden; font-family: "Segoe UI", system-ui, sans-serif; background: {bg_l}; -webkit-print-color-adjust: exact; print-color-adjust: exact; }}
.wrap {{ width: {W2:.3f}pt; height: {H2:.3f}pt; display: flex; flex-direction: row; }}
.back {{
  width: {BW:.3f}pt; height: {H2:.3f}pt; flex-shrink: 0;
  background: linear-gradient(155deg, {bg_l} 0%, #142436 60%, #0e2c33 100%);
  color: #e2e8f0; padding: {pad_top:.2f}pt {pad_spine:.2f}pt {pad_bottom:.2f}pt {pad_out:.2f}pt;
  display: flex; flex-direction: column; justify-content: space-between; position: relative;
}}
.back::before {{ content: ""; position: absolute; left: {pad_out:.2f}pt; top: {edge_pad + 22.0:.2f}pt; width: 92pt; height: 3pt; background: {primary}; border-radius: 2pt; }}
.back-main {{ display: flex; flex-direction: column; gap: 7pt; }}
h1 {{ font-size: 13pt; line-height: 1.24; font-weight: 800; color: #ffffff; }}
p {{ font-size: 8.8pt; line-height: 1.44; color: #cbd5e1; }}
ul {{ list-style: none; display: flex; flex-direction: column; gap: 4pt; }}
li {{ font-size: 8.6pt; line-height: 1.38; color: #e2e8f0; padding-left: 11pt; position: relative; }}
li::before {{ content: "▸"; position: absolute; left: 0; color: {accent}; font-weight: 800; }}
.bonus {{ background: rgba(20,184,166,0.12); border: 0.75pt solid rgba(45,212,191,0.45); border-radius: 5pt; padding: 6pt 9pt; font-size: 8.2pt; line-height: 1.38; color: #ccfbf1; }}
.back-bottom {{ display: flex; justify-content: space-between; align-items: flex-end; gap: 10pt; margin-top: 8pt; }}
.barcode {{ width: 146pt; height: 88pt; background: transparent; flex-shrink: 0; }}
.author-qr {{ display: flex; align-items: flex-end; gap: 8pt; flex: 1; }}
.qr {{ background: #ffffff; padding: 3pt; border-radius: 4pt; width: 54pt; flex-shrink: 0; }}
.qr img {{ width: 100%; height: auto; display: block; }}
.bio {{ font-size: 7.4pt; line-height: 1.35; color: #94a3b8; }}
.bio strong {{ color: #f8fafc; display: block; font-size: 8.2pt; margin-bottom: 1.5pt; }}
.spine {{ width: {SW:.3f}pt; height: {H2:.3f}pt; flex-shrink: 0; background: {bg_l}; display: flex; align-items: center; justify-content: center; }}
.spine-text {{ writing-mode: vertical-rl; text-orientation: mixed; font-size: {spine_font:.2f}pt; letter-spacing: 0.7pt; white-space: nowrap; display: flex; align-items: center; gap: 12pt; }}
.st {{ color: #ffffff; font-weight: 800; }} .sd {{ color: {accent}; font-weight: 800; }} .sa {{ color: #cbd5e1; }}
.front {{
  width: {FW + 2.0:.3f}pt; height: {H2:.3f}pt; flex-shrink: 0;
  background: linear-gradient(90deg, {bg_l} 0%, {bg_r} 100%);
  padding: {front_pad}; display: flex; align-items: center; justify-content: center; overflow: hidden;
}}
.front img {{ width: 100%; height: 100%; object-fit: {front_fit}; object-position: center; display: block; }}
</style></head><body><div class="wrap">
  <div class="back"><div class="back-main"><h1>{htmllib.escape(bc.get("headline", cfg["title"]))}</h1>{paras_html}<ul>{bullets_html}</ul>{closing_html}{bonus_html}</div><div class="back-bottom">{bottom_inner}</div></div>
  <div class="spine">{spine_html}</div>
  <div class="front"><img src="{cover_uri}" alt="Frontcover" /></div>
</div></body></html>"""

    html_tmp = os.path.join(out_dir, f"_tmp_{args.mode}_cover.html")
    pdf_out = os.path.join(out_dir, out_name)
    png_prev = os.path.join(out_dir, out_name.replace(".pdf", "_preview.png"))
    with open(html_tmp, "w", encoding="utf-8") as f:
        f.write(doc_html)

    chrome = find_chrome()
    url = "file:///" + html_tmp.replace("\\", "/")
    subprocess.run([chrome, "--headless=new", "--disable-gpu", "--no-sandbox", "--no-pdf-header-footer",
                    f"--print-to-pdf={pdf_out}", url], check=True, capture_output=True)
    subprocess.run([chrome, "--headless=new", "--disable-gpu", "--no-sandbox", "--hide-scrollbars",
                    f"--window-size={int(W * 96 / 72)},{int(H * 96 / 72)}",
                    f"--screenshot={png_prev}", url], check=True, capture_output=True)

    rd = PdfReader(pdf_out)
    pg = rd.pages[0]
    top = float(pg.mediabox.top)
    box = RectangleObject([0, top - H, W, top])
    for attr in ("mediabox", "cropbox", "trimbox", "bleedbox"):
        setattr(pg, attr, box)
    wr = PdfWriter()
    wr.add_page(pg)
    wr.add_metadata({"/Title": f"{cfg['title']} ({args.mode})", "/Author": cfg["author"]})
    with open(pdf_out, "wb") as fo:
        wr.write(fo)

    pr = PdfReader(pdf_out)
    mb = pr.pages[0].mediabox
    print(f"OK {pdf_out}: {float(mb.width)/PT_PER_IN:.4f} x {float(mb.height)/PT_PER_IN:.4f} in "
          f"({float(mb.width)/PT_PER_MM:.2f} x {float(mb.height)/PT_PER_MM:.2f} mm), {os.path.getsize(pdf_out):,} bytes")
    print(f"Vorschau: {png_prev}")


if __name__ == "__main__":
    main()
