"""Generischer Print-DOCX-Builder für Amazon KDP (6 x 9 in) & epubli (DIN A5: 14,8 x 21,0 cm).

Features:
- Liest Gesamtmanuskript & Metadaten aus book_config.json (themenneutral, keine festen Pfade)
- Modi: --format kdp | kdp_hardcover | epubli_a5
- Spiegelränder, automatische Silbentrennung (de-DE), Inline-Code ohne Silbentrennung (lang=zxx, noProof)
- Saubere Kastentitel (Blockquotes), Hurenkinder-Schutz (keepNext/keepLines), 2-stufiges TOC
- Bilder ohne automatische Word-Kompression (<w:doNotAutoCompressPictures/>)
- Optionaler automatischer Impressum-Austausch für Hardcover-ISBN oder epubli (neopubli + GPSR)

Aufruf:
  python build_print_docx.py --config book_config.json --format kdp
  python build_print_docx.py --config book_config.json --format kdp_hardcover --isbn 979...
  python build_print_docx.py --config book_config.json --format epubli_a5
"""
import argparse
import json
import os
import re
import struct
import sys
import zipfile
from datetime import datetime, timezone
from xml.sax.saxutils import escape

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from md_parse import parse_blocks, parse_inline, plain_text  # noqa: E402

W_NS = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"
R_NS = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"
WP_NS = "http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing"
A_NS = "http://schemas.openxmlformats.org/drawingml/2006/main"
PIC_NS = "http://schemas.openxmlformats.org/drawingml/2006/picture"
EMU_PER_TWIP = 635


def img_dimensions(path):
    data = open(path, "rb").read()
    if data[:8] == b"\x89PNG\r\n\x1a\n":
        return struct.unpack(">II", data[16:24])
    idx = 2
    while idx < len(data):
        if data[idx] != 0xFF:
            break
        m = data[idx + 1]
        if m in (0xC0, 0xC1, 0xC2):
            h, w = struct.unpack(">HH", data[idx + 5:idx + 9])
            return w, h
        idx += 2 + struct.unpack(">H", data[idx + 2:idx + 4])[0]
    return (1600, 1000)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--config", required=True)
    ap.add_argument("--format", choices=("kdp", "kdp_hardcover", "epubli_a5"), default="kdp")
    ap.add_argument("--isbn", default="", help="Optionale ISBN zum Ersetzen des Platzhalters {{ISBN}} im Manuskript")
    args = ap.parse_args()

    cfg_path = os.path.abspath(args.config)
    root = os.path.dirname(cfg_path)
    cfg = json.load(open(cfg_path, "r", encoding="utf-8"))
    colors = cfg.get("colors", {})
    col_primary = colors.get("primary", "#0F766E").lstrip("#")
    col_dark = colors.get("dark", "#0F172A").lstrip("#")
    col_slate = colors.get("slate", "#1E293B").lstrip("#")
    col_callout = colors.get("callout_bg", "#F0FDFA").lstrip("#")
    col_code = colors.get("code_bg", "#F1F5F9").lstrip("#")

    out_dir = os.path.join(root, cfg.get("build_dir", "build"))
    img_dir = os.path.join(root, cfg.get("images_dir", "abbildungen"))
    in_md = os.path.join(out_dir, f"{cfg['slug']}_GESAMTMANUSKRIPT.md")
    assert os.path.exists(in_md), f"Bitte zuerst build_manuscript.py ausführen ({in_md} fehlt)."

    md_text = open(in_md, "r", encoding="utf-8").read()

    # Impressum / ISBN sauber je Zielformat ersetzen
    if args.format == "epubli_a5":
        epubli_isbn = args.isbn or cfg.get("isbn_epubli", "")
        imp_lines = ([f"ISBN: {epubli_isbn} (Taschenbuch)"] if epubli_isbn else []) + [
            "Druck und Distribution im Auftrag des Autors: epubli – ein Service der neopubli GmbH, Köpenicker Straße 154a, 10997 Berlin",
            "Kontaktadresse nach EU-Produktsicherheitsverordnung (GPSR): `produktsicherheit@epubli.com`",
        ]
        md_text = re.sub(r"ISBN:[^\n]*", "\n\n".join(imp_lines), md_text, count=1)
        md_text = md_text.replace("{{ISBN}}", "\n\n".join(imp_lines))
    elif args.format == "kdp_hardcover":
        hc_isbn = args.isbn or cfg.get("isbn_kdp_hardcover", "")
        if hc_isbn:
            md_text = re.sub(r"ISBN:[^\n]*", f"ISBN: {hc_isbn} (Gebundene Ausgabe)", md_text, count=1)
            md_text = md_text.replace("{{ISBN}}", f"ISBN: {hc_isbn} (Gebundene Ausgabe)")
    else:
        pb_isbn = args.isbn or cfg.get("isbn_kdp_paperback", "")
        if pb_isbn:
            md_text = md_text.replace("{{ISBN}}", f"ISBN: {pb_isbn} (Taschenbuch)")

    # Seitenformat-Geometrie
    if args.format == "epubli_a5":
        PAGE_W, PAGE_H = 8391, 11906
        MARGIN_INNER, MARGIN_OUTER = 1020, 737
        MARGIN_TOP = MARGIN_BOTTOM = 1134
        HEADER_DIST = FOOTER_DIST = 567
        out_docx = os.path.join(out_dir, f"{cfg['slug']}_EPUBLI_A5.docx")
    else:
        PAGE_W, PAGE_H = 8640, 12960
        MARGIN_INNER, MARGIN_OUTER = 1080, 720
        MARGIN_TOP = MARGIN_BOTTOM = 1296
        HEADER_DIST = FOOTER_DIST = 648
        suffix = "KDP_HARDCOVER" if args.format == "kdp_hardcover" else "KDP_PRINT"
        out_docx = os.path.join(out_dir, f"{cfg['slug']}_{suffix}.docx")

    CONTENT_W = PAGE_W - MARGIN_INNER - MARGIN_OUTER
    CONTENT_H = PAGE_H - MARGIN_TOP - MARGIN_BOTTOM
    MAX_IMG_W = CONTENT_W * EMU_PER_TWIP
    MAX_IMG_H = int(CONTENT_H * EMU_PER_TWIP * 0.78)

    media_files, img_rels = {}, []
    next_rid, next_docpr = 20, 1

    def reg_img(path):
        nonlocal next_rid
        ext = os.path.splitext(path)[1].lower().lstrip(".") or "png"
        if path in media_files:
            return media_files[path][0]
        rid = f"rId{next_rid}"
        next_rid += 1
        target = f"media/img_{next_rid}.{ext}"
        media_files[path] = (rid, target, open(path, "rb").read())
        img_rels.append(f'<Relationship Id="{rid}" Type="{R_NS}/image" Target="{target}"/>')
        return rid

    def runs_xml(s, base_sz=None, italic_all=False, bold_all=False, in_table=False, color=None):
        out = []
        for sg in parse_inline(s):
            txt = sg.text
            if in_table:
                txt = re.sub(r"\S{16,}", lambda m: re.sub(r"([/_\-\.:])", "\\1\u200b", m.group(0)), txt)
            rpr = []
            if sg.code:
                rpr.append('<w:rFonts w:ascii="Consolas" w:hAnsi="Consolas" w:cs="Consolas"/><w:noProof/>')
            if sg.bold or bold_all:
                rpr.append("<w:b/>")
            if sg.italic or italic_all:
                rpr.append("<w:i/>")
            if color:
                rpr.append(f'<w:color w:val="{color}"/>')
            if sg.code:
                rpr.append(f'<w:sz w:val="{16 if in_table else 18}"/>')
                if color != "FFFFFF":
                    rpr.append(f'<w:shd w:val="clear" w:color="auto" w:fill="{col_code}"/>')
                rpr.append('<w:lang w:val="zxx" w:eastAsia="zxx"/>')
            elif base_sz:
                rpr.append(f'<w:sz w:val="{base_sz}"/>')
            rpr_s = f"<w:rPr>{''.join(rpr)}</w:rPr>" if rpr else ""
            out.append(f'<w:r>{rpr_s}<w:t xml:space="preserve">{escape(txt)}</w:t></w:r>')
        return "".join(out)

    def ppr_xml(style=None, keep_next=False, keep_lines=False, page_break=False, before="0", after="120",
                line="276", left=None, hanging=None, shading=None, border_left=False, jc=None):
        p = []
        if style:
            p.append(f'<w:pStyle w:val="{style}"/>')
        if keep_next:
            p.append("<w:keepNext/>")
        if keep_lines:
            p.append("<w:keepLines/>")
        if page_break:
            p.append("<w:pageBreakBefore/>")
        if border_left:
            p.append(f'<w:pBdr><w:left w:val="single" w:sz="18" w:space="8" w:color="{col_primary}"/></w:pBdr>')
        if shading:
            p.append(f'<w:shd w:val="clear" w:color="auto" w:fill="{shading}"/>')
        p.append(f'<w:spacing w:before="{before}" w:after="{after}" w:line="{line}" w:lineRule="auto"/>')
        if left is not None or hanging is not None:
            a = (f' w:left="{left}"' if left is not None else "") + (f' w:hanging="{hanging}"' if hanging is not None else "")
            p.append(f"<w:ind{a}/>")
        if jc:
            p.append(f'<w:jc w:val="{jc}"/>')
        return f"<w:pPr>{''.join(p)}</w:pPr>"

    def make_para(txt, italic_all=False, **kw):
        return f"<w:p>{ppr_xml(**kw)}{runs_xml(txt, italic_all=italic_all)}</w:p>"

    def make_img(abs_path, caption=None):
        nonlocal next_docpr
        rid = reg_img(abs_path)
        w, h = img_dimensions(abs_path)
        cx = int(MAX_IMG_W)
        cy = int(cx * h / max(w, 1))
        if cy > MAX_IMG_H:
            cy = MAX_IMG_H
            cx = int(cy * w / max(h, 1))
        dp = next_docpr
        next_docpr += 1
        draw = (
            f'<w:p>{ppr_xml(keep_next=bool(caption), keep_lines=True, before="120", after="60", jc="center")}'
            f'<w:r><w:drawing><wp:inline distT="0" distB="0" distL="0" distR="0" xmlns:wp="{WP_NS}">'
            f'<wp:extent cx="{cx}" cy="{cy}"/><wp:docPr id="{dp}" name="Img{dp}"/>'
            f'<a:graphic xmlns:a="{A_NS}"><a:graphicData uri="{PIC_NS}"><pic:pic xmlns:pic="{PIC_NS}">'
            f'<pic:nvPicPr><pic:cNvPr id="{dp}" name="Img{dp}"/><pic:cNvPicPr/></pic:nvPicPr>'
            f'<pic:blipFill><a:blip r:embed="{rid}"/><a:stretch><a:fillRect/></a:stretch></pic:blipFill>'
            f'<pic:spPr><a:xfrm><a:off x="0" y="0"/><a:ext cx="{cx}" cy="{cy}"/></a:xfrm>'
            f'<a:prstGeom prst="rect"><a:avLst/></a:prstGeom></pic:spPr></pic:pic></a:graphicData></a:graphic>'
            f'</wp:inline></w:drawing></w:r></w:p>'
        )
        if caption:
            draw += make_para(caption, style="Caption", before="40", after="140", jc="center", keep_lines=True)
        return draw

    def make_toc():
        return (
            make_para("Inhaltsverzeichnis", style="TOCHeading", page_break=True, before="0", after="180", keep_next=True)
            + '<w:p><w:r><w:fldChar w:fldCharType="begin"/></w:r>'
            + '<w:r><w:instrText xml:space="preserve"> TOC \\o "1-2" \\h \\z \\u </w:instrText></w:r>'
            + '<w:r><w:fldChar w:fldCharType="separate"/></w:r>'
            + '<w:r><w:t>Inhaltsverzeichnis wird beim Word-Export aktualisiert.</w:t></w:r>'
            + '<w:r><w:fldChar w:fldCharType="end"/></w:r></w:p>'
        )

    def make_table(rows):
        ncols = max(len(r) for r in rows)
        cw = CONTENT_W // max(ncols, 1)
        grid = "".join(f'<w:gridCol w:w="{cw}"/>' for _ in range(ncols))
        trs = []
        for ri, row in enumerate(rows):
            is_hdr = ri == 0
            tcs = []
            for ci in range(ncols):
                val = row[ci] if ci < len(row) else ""
                shd = f'<w:shd w:val="clear" w:color="auto" w:fill="{col_slate if is_hdr else ("F8FAFC" if ri % 2 == 0 else "FFFFFF")}"/>'
                runs = runs_xml(val, base_sz="17", bold_all=is_hdr, in_table=True, color=("FFFFFF" if is_hdr else None))
                tcs.append(
                    f'<w:tc><w:tcPr><w:tcW w:w="{cw}" w:type="dxa"/>{shd}'
                    f'<w:tcMar><w:top w:w="70" w:type="dxa"/><w:bottom w:w="70" w:type="dxa"/>'
                    f'<w:left w:w="90" w:type="dxa"/><w:right w:w="90" w:type="dxa"/></w:tcMar></w:tcPr>'
                    f'<w:p>{ppr_xml(keep_next=(is_hdr or len(rows) <= 7), before="0", after="0", line="240")}{runs}</w:p></w:tc>'
                )
            hdr_tag = "<w:tblHeader/>" if is_hdr else ""
            trs.append(f'<w:tr><w:trPr>{hdr_tag}<w:cantSplit/></w:trPr>{"".join(tcs)}</w:tr>')
        return (
            f'<w:tbl><w:tblPr><w:tblW w:w="{CONTENT_W}" w:type="dxa"/>'
            f'<w:tblBorders><w:top w:val="single" w:sz="6" w:color="CBD5E1"/>'
            f'<w:bottom w:val="single" w:sz="6" w:color="CBD5E1"/>'
            f'<w:insideH w:val="single" w:sz="4" w:color="E2E8F0"/></w:tblBorders>'
            f'<w:tblLayout w:type="fixed"/></w:tblPr><w:tblGrid>{grid}</w:tblGrid>{"".join(trs)}</w:tbl>'
            + make_para("", before="0", after="80")
        )

    def sect_pr(start_type="nextPage", with_hf=False, restart=False):
        hf = (
            '<w:headerReference w:type="even" r:id="rId10"/>'
            '<w:headerReference w:type="default" r:id="rId11"/>'
            '<w:footerReference w:type="even" r:id="rId12"/>'
            '<w:footerReference w:type="default" r:id="rId13"/>'
        ) if with_hf else ""
        pgnum = '<w:pgNumType w:start="1"/>' if restart else ""
        return (
            f'<w:sectPr>{hf}<w:type w:val="{start_type}"/>'
            f'<w:pgSz w:w="{PAGE_W}" w:h="{PAGE_H}"/>'
            f'<w:pgMar w:top="{MARGIN_TOP}" w:right="{MARGIN_OUTER}" w:bottom="{MARGIN_BOTTOM}" '
            f'w:left="{MARGIN_INNER}" w:header="{HEADER_DIST}" w:footer="{FOOTER_DIST}" w:gutter="0"/>'
            f'{pgnum}<w:titlePg/></w:sectPr>'
        )

    blocks = parse_blocks(md_text.splitlines())
    figures_cfg = cfg.get("figures", {})
    body, first_h1, toc_added, main_started = [], True, False, False

    for bi, b in enumerate(blocks):
        t = b["type"]
        if t == "hr":
            continue
        if t == "heading":
            lvl, txt = b["level"], b["text"]
            if lvl == 1:
                if first_h1:
                    first_h1 = False
                    body.append(make_para(txt, style="BookTitle", before="2000", after="220"))
                else:
                    if not toc_added:
                        body.append(make_toc())
                        toc_added = True
                    # Neue Sektion je H1-Kapitel
                    if not main_started:
                        body.append(f"<w:p><w:pPr>{sect_pr('nextPage', with_hf=False)}</w:pPr></w:p>")
                        main_started = True
                    else:
                        body.append(f"<w:p><w:pPr>{sect_pr('nextPage', with_hf=True, restart=False)}</w:pPr></w:p>")
                    body.append(make_para(txt, style="Heading1", before="120", after="180"))
            elif lvl == 2:
                st = "FrontHeading" if not main_started else "Heading2"
                body.append(make_para(txt, style=st, before="240", after="100"))
            elif lvl == 3:
                body.append(make_para(txt, style="Heading3", before="180", after="80"))
            else:
                body.append(make_para(txt, style="Heading4", before="140", after="60"))
        elif t == "quote":
            ps = b["paras"]
            for qi, qp in enumerate(ps):
                body.append(make_para(qp, keep_lines=True, keep_next=(qi < len(ps) - 1), left="300",
                                      shading=col_callout, border_left=True,
                                      before="80" if qi == 0 else "0", after="140" if qi == len(ps) - 1 else "60"))
        elif t == "code":
            lines = b["lines"]
            keep_all = len(lines) <= 28
            for ci, cl in enumerate(lines):
                ppr = ppr_xml(keep_next=(keep_all and ci < len(lines) - 1), keep_lines=True,
                              before="80" if ci == 0 else "0", after="120" if ci == len(lines) - 1 else "0",
                              line="220", left="220", shading=col_code, border_left=True)
                run = (f'<w:r><w:rPr><w:rFonts w:ascii="Consolas" w:hAnsi="Consolas" w:cs="Consolas"/>'
                       f'<w:noProof/><w:sz w:val="16"/><w:lang w:val="zxx" w:eastAsia="zxx"/></w:rPr>'
                       f'<w:t xml:space="preserve">{escape(cl if cl else " ")}</w:t></w:r>')
                body.append(f"<w:p>{ppr}{run}</w:p>")
        elif t == "table":
            body.append(make_table(b["rows"]))
        elif t == "figure":
            fname = figures_cfg.get(b["num"], "")
            fpath = os.path.join(img_dir, fname) if fname else ""
            if fpath and os.path.exists(fpath):
                body.append(make_img(fpath, f"Abbildung {b['num']}: {plain_text(b['desc'])}"))
            else:
                body.append(make_para(f"[Abbildung {b['num']}: {plain_text(b['desc'])}]", italic_all=True, shading="FEF3C7"))
        elif t == "li":
            bullet = (b["number"] + " ") if b["ordered"] else "• "
            left = 360 + b["level"] * 280
            body.append(make_para(bullet + b["text"], before="0", after="60", left=str(left), hanging="240"))
        elif t == "li_para":
            body.append(make_para(b["text"], before="0", after="60", left=str(360 + b["level"] * 280)))
        elif t == "para":
            ptxt = b["text"].strip()
            if ptxt.startswith("**Tabelle ") and ptxt.endswith("**"):
                body.append(make_para(ptxt, style="Caption", before="40", after="140", keep_lines=True))
            else:
                prev_h = bi > 0 and blocks[bi - 1]["type"] == "heading" and blocks[bi - 1]["level"] >= 2
                short_lead = prev_h and len(ptxt) <= 150
                is_lbl = ptxt.startswith("**") and ptxt.endswith("**") and ptxt.count("**") == 2 and len(ptxt) < 120
                body.append(make_para(ptxt, keep_next=(is_lbl or short_lead), keep_lines=(is_lbl or short_lead)))

    def pstyle(sid, name, ppr="", rpr="", outline=None):
        o = f'<w:outlineLvl w:val="{outline}"/>' if outline is not None else ""
        return (f'<w:style w:type="paragraph" w:styleId="{sid}"><w:name w:val="{name}"/>'
                f'<w:basedOn w:val="Normal"/><w:qFormat/><w:pPr>{ppr}{o}</w:pPr><w:rPr>{rpr}</w:rPr></w:style>')

    lang = cfg.get("language", "de-DE")
    styles_xml = (
        f'<?xml version="1.0" encoding="UTF-8" standalone="yes"?><w:styles xmlns:w="{W_NS}">'
        f'<w:docDefaults><w:rPrDefault><w:rPr><w:rFonts w:ascii="Calibri" w:hAnsi="Calibri" w:cs="Calibri"/>'
        f'<w:color w:val="{col_dark}"/><w:sz w:val="21"/><w:lang w:val="{lang}"/></w:rPr></w:rPrDefault>'
        f'<w:pPrDefault><w:pPr><w:widowControl/><w:spacing w:after="120" w:line="276" w:lineRule="auto"/></w:pPr></w:pPrDefault></w:docDefaults>'
        '<w:style w:type="paragraph" w:default="1" w:styleId="Normal"><w:name w:val="Normal"/><w:qFormat/><w:pPr><w:widowControl/></w:pPr></w:style>'
        + pstyle("BookTitle", "Book Title", "<w:keepNext/>", f'<w:b/><w:color w:val="{col_dark}"/><w:sz w:val="50"/>')
        + pstyle("TOCHeading", "TOC Heading", "<w:keepNext/>", f'<w:b/><w:color w:val="{col_slate}"/><w:sz w:val="32"/>')
        + pstyle("FrontHeading", "Front Heading", "<w:keepNext/>", f'<w:b/><w:color w:val="{col_primary}"/><w:sz w:val="24"/>')
        + pstyle("Heading1", "heading 1", "<w:keepNext/><w:keepLines/>", f'<w:b/><w:color w:val="{col_slate}"/><w:sz w:val="32"/>', outline=0)
        + pstyle("Heading2", "heading 2", "<w:keepNext/><w:keepLines/>", f'<w:b/><w:color w:val="{col_primary}"/><w:sz w:val="25"/>', outline=1)
        + pstyle("Heading3", "heading 3", "<w:keepNext/><w:keepLines/>", f'<w:b/><w:color w:val="{col_slate}"/><w:sz w:val="22"/>', outline=2)
        + pstyle("Heading4", "heading 4", "<w:keepNext/><w:keepLines/>", '<w:b/><w:i/><w:color w:val="334155"/><w:sz w:val="21"/>', outline=3)
        + pstyle("Caption", "caption", "<w:keepLines/>", '<w:i/><w:color w:val="475569"/><w:sz w:val="18"/>')
        + pstyle("TOC1", "toc 1", '<w:spacing w:before="100" w:after="40"/>', "<w:b/>")
        + pstyle("TOC2", "toc 2", '<w:spacing w:before="0" w:after="20"/><w:ind w:left="284"/>', '<w:sz w:val="20"/>')
        + "</w:styles>"
    )
    settings_xml = (
        f'<?xml version="1.0" encoding="UTF-8" standalone="yes"?><w:settings xmlns:w="{W_NS}">'
        f'<w:mirrorMargins/><w:autoHyphenation/><w:consecutiveHyphenLimit w:val="3"/>'
        f'<w:doNotHyphenateCaps/><w:evenAndOddHeaders/><w:updateFields w:val="true"/>'
        f'<w:themeFontLang w:val="{lang}"/><w:doNotAutoCompressPictures/></w:settings>'
    )
    hdr_txt = f"{cfg['title']} – {cfg['author']}"
    hdr_even = f'<?xml version="1.0" encoding="UTF-8" standalone="yes"?><w:hdr xmlns:w="{W_NS}"><w:p><w:pPr><w:jc w:val="left"/></w:pPr><w:r><w:rPr><w:sz w:val="17"/><w:color w:val="64748B"/></w:rPr><w:t>{escape(hdr_txt)}</w:t></w:r></w:p></w:hdr>'
    hdr_odd = f'<?xml version="1.0" encoding="UTF-8" standalone="yes"?><w:hdr xmlns:w="{W_NS}"><w:p><w:pPr><w:jc w:val="right"/></w:pPr><w:r><w:rPr><w:sz w:val="17"/><w:color w:val="64748B"/></w:rPr><w:t>{escape(cfg["title"])}</w:t></w:r></w:p></w:hdr>'
    ftr = lambda align: f'<?xml version="1.0" encoding="UTF-8" standalone="yes"?><w:ftr xmlns:w="{W_NS}"><w:p><w:pPr><w:jc w:val="{align}"/></w:pPr><w:r><w:rPr><w:sz w:val="18"/><w:color w:val="475569"/></w:rPr><w:fldChar w:fldCharType="begin"/><w:instrText> PAGE </w:instrText><w:fldChar w:fldCharType="separate"/><w:t>1</w:t><w:fldChar w:fldCharType="end"/></w:r></w:p></w:ftr>'

    doc_xml = f'<?xml version="1.0" encoding="UTF-8" standalone="yes"?><w:document xmlns:w="{W_NS}" xmlns:r="{R_NS}"><w:body>{"".join(body)}{sect_pr("nextPage", with_hf=True, restart=not main_started)}</w:body></w:document>'
    now_iso = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    core_xml = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<cp:coreProperties xmlns:cp="http://schemas.openxmlformats.org/package/2006/metadata/core-properties" '
        'xmlns:dc="http://purl.org/dc/elements/1.1/" xmlns:dcterms="http://purl.org/dc/terms/" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance">'
        f'<dc:title>{escape(cfg["title"])}</dc:title><dc:subject>{escape(cfg.get("subtitle", ""))}</dc:subject>'
        f'<dc:creator>{escape(cfg["author"])}</dc:creator><dc:language>{lang}</dc:language>'
        f'<dcterms:created xsi:type="dcterms:W3CDTF">{now_iso}</dcterms:created></cp:coreProperties>'
    )
    ct_xml = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">'
        '<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>'
        '<Default Extension="xml" ContentType="application/xml"/>'
        '<Default Extension="png" ContentType="image/png"/><Default Extension="jpg" ContentType="image/jpeg"/>'
        '<Override PartName="/word/document.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.document.main+xml"/>'
        '<Override PartName="/word/styles.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.styles+xml"/>'
        '<Override PartName="/word/settings.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.settings+xml"/>'
        '<Override PartName="/word/header1.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.header+xml"/>'
        '<Override PartName="/word/header2.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.header+xml"/>'
        '<Override PartName="/word/footer1.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.footer+xml"/>'
        '<Override PartName="/word/footer2.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.footer+xml"/>'
        '<Override PartName="/docProps/core.xml" ContentType="application/vnd.openxmlformats-package.core-properties+xml"/></Types>'
    )
    root_rels = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
        f'<Relationship Id="rId1" Type="{R_NS}/officeDocument" Target="word/document.xml"/>'
        '<Relationship Id="rId2" Type="http://schemas.openxmlformats.org/package/2006/relationships/metadata/core-properties" Target="docProps/core.xml"/></Relationships>'
    )
    doc_rels = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
        f'<Relationship Id="rId1" Type="{R_NS}/styles" Target="styles.xml"/>'
        f'<Relationship Id="rId4" Type="{R_NS}/settings" Target="settings.xml"/>'
        f'<Relationship Id="rId10" Type="{R_NS}/header" Target="header1.xml"/>'
        f'<Relationship Id="rId11" Type="{R_NS}/header" Target="header2.xml"/>'
        f'<Relationship Id="rId12" Type="{R_NS}/footer" Target="footer1.xml"/>'
        f'<Relationship Id="rId13" Type="{R_NS}/footer" Target="footer2.xml"/>'
        + "".join(img_rels) + "</Relationships>"
    )

    with zipfile.ZipFile(out_docx, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("[Content_Types].xml", ct_xml)
        z.writestr("_rels/.rels", root_rels)
        z.writestr("docProps/core.xml", core_xml)
        z.writestr("word/_rels/document.xml.rels", doc_rels)
        z.writestr("word/document.xml", doc_xml)
        z.writestr("word/styles.xml", styles_xml)
        z.writestr("word/settings.xml", settings_xml)
        z.writestr("word/header1.xml", hdr_even)
        z.writestr("word/header2.xml", hdr_odd)
        z.writestr("word/footer1.xml", ftr("left"))
        z.writestr("word/footer2.xml", ftr("right"))
        for _, target, raw in media_files.values():
            z.writestr(f"word/{target}", raw)

    print(f"OK DOCX ({args.format}): {out_docx} ({os.path.getsize(out_docx):,} bytes, {len(media_files)} Bilder)")


if __name__ == "__main__":
    main()
