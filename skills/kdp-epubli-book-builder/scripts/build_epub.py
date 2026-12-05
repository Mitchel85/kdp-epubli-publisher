"""Generischer EPUB-3-Generator für Amazon KDP & Tolino Media (themenneutral).

Liest Gesamtmanuskript & Frontcover aus book_config.json und erzeugt eine valide EPUB-3-Datei
inkl. Cover, nav.xhtml (EPUB 3 Navigation), toc.ncx (Abwärtskompatibilität) und eingebetteter Bilder.

Aufruf:
  python build_epub.py --config book_config.json
"""
import argparse
import html as htmllib
import json
import os
import sys
import uuid
import zipfile
from datetime import datetime, timezone

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from md_parse import parse_blocks, parse_inline, plain_text, split_chapters  # noqa: E402


def render_inline(s):
    out = []
    for sg in parse_inline(s):
        t = htmllib.escape(sg.text)
        if sg.code:
            t = f"<code>{t}</code>"
        if sg.bold:
            t = f"<strong>{t}</strong>"
        if sg.italic:
            t = f"<em>{t}</em>"
        out.append(t)
    return "".join(out)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--config", required=True)
    args = ap.parse_args()

    cfg_path = os.path.abspath(args.config)
    root = os.path.dirname(cfg_path)
    cfg = json.load(open(cfg_path, "r", encoding="utf-8"))
    out_dir = os.path.join(root, cfg.get("build_dir", "build"))
    img_dir = os.path.join(root, cfg.get("images_dir", "abbildungen"))
    in_md = os.path.join(out_dir, f"{cfg['slug']}_GESAMTMANUSKRIPT.md")
    cover_rel = (cfg.get("front_cover_jpg") or "").strip()
    cover_jpg = os.path.join(root, cover_rel) if cover_rel else ""
    has_cover = bool(cover_jpg and os.path.exists(cover_jpg))
    assert os.path.exists(in_md), f"Gesamtmanuskript fehlt: {in_md}"
    if cover_rel and not has_cover:
        raise FileNotFoundError(f"Konfiguriertes Frontcover fehlt: {cover_jpg}")

    md_text = open(in_md, "r", encoding="utf-8").read()
    chapters = split_chapters(md_text)
    figures_cfg = cfg.get("figures", {})
    colors = cfg.get("colors", {})
    primary = colors.get("primary", "#0F766E")

    css = f"""body {{ font-family: Georgia, serif; line-height: 1.55; margin: 1em; color: #111; }}
h1 {{ font-family: sans-serif; color: #1e293b; font-size: 1.6em; margin: 1.2em 0 0.6em; }}
h2 {{ font-family: sans-serif; color: {primary}; font-size: 1.25em; margin: 1.1em 0 0.5em; }}
h3 {{ font-family: sans-serif; font-size: 1.05em; margin: 0.9em 0 0.4em; }}
code {{ font-family: monospace; background: #f1f5f9; padding: 0.1em 0.3em; font-size: 0.9em; }}
pre {{ background: #f1f5f9; border-left: 3px solid {primary}; padding: 0.7em; overflow-x: auto; font-size: 0.85em; white-space: pre-wrap; }}
blockquote {{ background: #f0fdfa; border-left: 3px solid {primary}; margin: 0.8em 0; padding: 0.6em 0.9em; }}
table {{ border-collapse: collapse; width: 100%; margin: 0.8em 0; font-size: 0.9em; }}
th, td {{ border: 1px solid #cbd5e1; padding: 0.4em 0.5em; text-align: left; }}
th {{ background: #1e293b; color: #fff; }}
figure {{ text-align: center; margin: 1em 0; }}
figure img {{ max-width: 100%; height: auto; }}
figcaption {{ font-size: 0.85em; font-style: italic; color: #475569; margin-top: 0.3em; }}"""

    used_imgs = {}
    xhtml_files, nav_entries = [], []

    for ci, (split_title, ch_lines) in enumerate(chapters, 1):
        blocks = parse_blocks(ch_lines)
        ch_title = plain_text(split_title) if split_title else f"Kapitel {ci}"
        parts, in_ul = [], False

        def close_ul():
            nonlocal in_ul
            if in_ul:
                parts.append("</ul>")
                in_ul = False

        for b in blocks:
            t = b["type"]
            if t != "li":
                close_ul()
            if t == "heading":
                lvl = min(b["level"], 4)
                if lvl == 1 and ch_title == f"Kapitel {ci}":
                    ch_title = plain_text(b["text"])
                parts.append(f"<h{lvl}>{render_inline(b['text'])}</h{lvl}>")
            elif t == "para":
                parts.append(f"<p>{render_inline(b['text'])}</p>")
            elif t == "quote":
                inner = "".join(f"<p>{render_inline(qp)}</p>" for qp in b["paras"])
                parts.append(f"<blockquote>{inner}</blockquote>")
            elif t == "code":
                parts.append(f"<pre><code>{htmllib.escape(chr(10).join(b['lines']))}</code></pre>")
            elif t == "li":
                if not in_ul:
                    parts.append("<ul>")
                    in_ul = True
                parts.append(f"<li>{render_inline(b['text'])}</li>")
            elif t == "table":
                hdr = "".join(f"<th>{render_inline(c)}</th>" for c in b["rows"][0])
                rows_html = "".join("<tr>" + "".join(f"<td>{render_inline(c)}</td>" for c in r) + "</tr>" for r in b["rows"][1:])
                parts.append(f"<table><thead><tr>{hdr}</tr></thead><tbody>{rows_html}</tbody></table>")
            elif t == "figure":
                fn = figures_cfg.get(b["num"], "")
                fp = os.path.join(img_dir, fn) if fn else ""
                if fp and os.path.exists(fp):
                    used_imgs[fn] = fp
                    cap = htmllib.escape(f"Abbildung {b['num']}: {plain_text(b['desc'])}")
                    parts.append(f'<figure><img src="images/{fn}" alt="{cap}"/><figcaption>{cap}</figcaption></figure>')
        close_ul()
        fname = f"ch_{ci:02d}.xhtml"
        xhtml = (
            '<?xml version="1.0" encoding="UTF-8"?>'
            '<html xmlns="http://www.w3.org/1999/xhtml" lang="de"><head>'
            f'<title>{htmllib.escape(ch_title)}</title><link rel="stylesheet" type="text/css" href="style.css"/>'
            f'</head><body>{"".join(parts)}</body></html>'
        )
        xhtml_files.append((fname, ch_title, xhtml))
        nav_entries.append((fname, ch_title))

    book_uid = f"urn:uuid:{uuid.uuid4()}"
    modified = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    lang = cfg.get("language", "de-DE").split("-")[0]

    cover_xhtml = (
        '<?xml version="1.0" encoding="UTF-8"?>'
        '<html xmlns="http://www.w3.org/1999/xhtml"><head><title>Cover</title></head>'
        '<body style="margin:0;text-align:center;"><img src="images/cover.jpg" alt="Cover" style="max-width:100%;height:auto;"/></body></html>'
    )
    nav_lis = "".join(f'<li><a href="{fn}">{htmllib.escape(ti)}</a></li>' for fn, ti in nav_entries)
    nav_xhtml = (
        '<?xml version="1.0" encoding="UTF-8"?>'
        '<html xmlns="http://www.w3.org/1999/xhtml" xmlns:epub="http://www.idpf.org/2007/ops">'
        f'<head><title>Inhaltsverzeichnis</title><link rel="stylesheet" type="text/css" href="style.css"/></head>'
        f'<body><nav epub:type="toc" id="toc"><h1>Inhaltsverzeichnis</h1><ol>{nav_lis}</ol></nav></body></html>'
    )
    ncx_pts = "".join(
        f'<navPoint id="np{i}" playOrder="{i}"><navLabel><text>{htmllib.escape(ti)}</text></navLabel><content src="{fn}"/></navPoint>'
        for i, (fn, ti) in enumerate(nav_entries, 1)
    )
    toc_ncx = (
        '<?xml version="1.0" encoding="UTF-8"?><ncx xmlns="http://www.daisy.org/z3986/2005/ncx/" version="2005-1">'
        f'<head><meta name="dtb:uid" content="{book_uid}"/></head>'
        f'<docTitle><text>{htmllib.escape(cfg["title"])}</text></docTitle><navMap>{ncx_pts}</navMap></ncx>'
    )

    manifest = [
        '<item id="nav" href="nav.xhtml" media-type="application/xhtml+xml" properties="nav"/>',
        '<item id="ncx" href="toc.ncx" media-type="application/x-dtbncx+xml"/>',
        '<item id="css" href="style.css" media-type="text/css"/>',
    ]
    spine = []
    if has_cover:
        cover_mt = "image/png" if cover_jpg.lower().endswith(".png") else "image/jpeg"
        manifest.append(f'<item id="cover-img" href="images/cover.jpg" media-type="{cover_mt}" properties="cover-image"/>')
        manifest.append('<item id="cover" href="cover.xhtml" media-type="application/xhtml+xml"/>')
        spine.append('<itemref idref="cover"/>')
    for i, (fn, _, _) in enumerate(xhtml_files, 1):
        manifest.append(f'<item id="ch{i}" href="{fn}" media-type="application/xhtml+xml"/>')
        spine.append(f'<itemref idref="ch{i}"/>')
    for i, fn in enumerate(sorted(used_imgs), 1):
        mt = "image/jpeg" if fn.lower().endswith((".jpg", ".jpeg")) else "image/png"
        manifest.append(f'<item id="img{i}" href="images/{fn}" media-type="{mt}"/>')

    cover_meta = '<meta name="cover" content="cover-img"/>' if has_cover else ""
    opf = (
        '<?xml version="1.0" encoding="UTF-8"?>'
        '<package xmlns="http://www.idpf.org/2007/opf" version="3.0" unique-identifier="uid">'
        '<metadata xmlns:dc="http://purl.org/dc/elements/1.1/">'
        f'<dc:identifier id="uid">{book_uid}</dc:identifier>'
        f'<dc:title>{htmllib.escape(cfg["title"])}</dc:title>'
        f'<dc:creator>{htmllib.escape(cfg["author"])}</dc:creator>'
        f'<dc:language>{lang}</dc:language>'
        f'<meta property="dcterms:modified">{modified}</meta>{cover_meta}</metadata>'
        f'<manifest>{"".join(manifest)}</manifest><spine toc="ncx">{"".join(spine)}</spine></package>'
    )
    container_xml = (
        '<?xml version="1.0" encoding="UTF-8"?>'
        '<container version="1.0" xmlns="urn:oasis:names:tc:opendocument:xmlns:container">'
        '<rootfiles><rootfile full-path="OEBPS/content.opf" media-type="application/oebps-package+xml"/></rootfiles></container>'
    )

    out_epub = os.path.join(out_dir, f"{cfg['slug']}_KINDLE.epub")
    with zipfile.ZipFile(out_epub, "w") as z:
        z.writestr("mimetype", "application/epub+zip", compress_type=zipfile.ZIP_STORED)
        z.writestr("META-INF/container.xml", container_xml, compress_type=zipfile.ZIP_DEFLATED)
        z.writestr("OEBPS/content.opf", opf, compress_type=zipfile.ZIP_DEFLATED)
        z.writestr("OEBPS/style.css", css, compress_type=zipfile.ZIP_DEFLATED)
        if has_cover:
            z.writestr("OEBPS/cover.xhtml", cover_xhtml, compress_type=zipfile.ZIP_DEFLATED)
            z.write(cover_jpg, "OEBPS/images/cover.jpg", compress_type=zipfile.ZIP_DEFLATED)
        z.writestr("OEBPS/nav.xhtml", nav_xhtml, compress_type=zipfile.ZIP_DEFLATED)
        z.writestr("OEBPS/toc.ncx", toc_ncx, compress_type=zipfile.ZIP_DEFLATED)
        for fn, _, xh in xhtml_files:
            z.writestr(f"OEBPS/{fn}", xh, compress_type=zipfile.ZIP_DEFLATED)
        for fn, fp in used_imgs.items():
            z.write(fp, f"OEBPS/images/{fn}", compress_type=zipfile.ZIP_DEFLATED)

    print(f"OK EPUB 3: {out_epub} ({os.path.getsize(out_epub):,} bytes, {len(xhtml_files)} Kapitel, {len(used_imgs)} Bilder)")


if __name__ == "__main__":
    main()
