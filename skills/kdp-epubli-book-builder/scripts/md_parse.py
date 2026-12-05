"""Gemeinsamer Markdown-Parser für Buch-Build-Skripte (KDP & epubli).

Wird von build_print_docx.py (Druck-DOCX für KDP & epubli) und build_epub.py (EPUB 3)
verwendet, damit alle Ausgabeformate dieselbe Markdown-Auslegung haben.

Unterstützt:
- Inline: **fett**, *kursiv*, verschachtelt (Kursiv in Fett und umgekehrt),
  `code`, ``code mit ` Backtick``, ```code mit `` Doppel-Backticks```, Backslash-Escapes \\* \\` \\_
- Blöcke: Überschriften #–######, Code-Fences (auch eingerückt in Listen, mit Dedent),
  Tabellen, Zitate, Abbildungsmarker *[ABBILDUNG X.Y: …]*, Trennlinien ---,
  ungeordnete/geordnete/Checkbox-Listen mit Ebenen (Einrückung) und Folgeabsätzen.
"""
import re
from collections import namedtuple

Seg = namedtuple("Seg", "text bold italic code")

_CODE_RUN = re.compile(r"`+")
_ESCAPABLE = "`*_"


def _find_code_close(s, start, n):
    for m in _CODE_RUN.finditer(s, start):
        if len(m.group(0)) == n:
            return m.start()
    return -1


def _skip_code(s, j):
    """s[j] beginnt mit Backticks: Index hinter dem schließenden Lauf oder None."""
    n = len(_CODE_RUN.match(s, j).group(0))
    k = _find_code_close(s, j + n, n)
    return None if k < 0 else k + n


def _find_close(s, j, delim):
    """Sucht das schließende Trennzeichen ('**' oder '*') ab Position j.

    Code-Spans werden übersprungen; ein verschachteltes Gegenstück (Kursiv in Fett bzw.
    Fett in Kursiv) wird als Ganzes übersprungen. Schließer darf nicht auf Leerraum folgen.
    """
    L = len(s)
    while j < L:
        c = s[j]
        if c == "\\" and j + 1 < L:
            j += 2
            continue
        if c == "`":
            e = _skip_code(s, j)
            j = e if e is not None else j + len(_CODE_RUN.match(s, j).group(0))
            continue
        if delim == "**":
            if s.startswith("**", j):
                if j > 0 and not s[j - 1].isspace():
                    return j
                j += 2
                continue
            if c == "*":
                if j + 1 < L and not s[j + 1].isspace():
                    e = _find_close(s, j + 1, "*")
                    if e >= 0:
                        j = e + 1
                        continue
                j += 1
                continue
        else:  # '*'
            if s.startswith("**", j):
                if j + 2 < L and not s[j + 2].isspace():
                    e = _find_close(s, j + 2, "**")
                    if e >= 0:
                        j = e + 2
                        continue
                # '**' direkt nach Text kann Kursiv-Ende + Fett sein: einzelnes '*' prüfen
                if j > 0 and not s[j - 1].isspace():
                    return j
                j += 2
                continue
            if c == "*" and j > 0 and not s[j - 1].isspace():
                return j
        j += 1
    return -1


def parse_inline(s, bold=False, italic=False):
    """Zerlegt eine Markdown-Zeile in Segmente (text, bold, italic, code)."""
    segs = []
    buf = []

    def flush():
        if buf:
            segs.append(Seg("".join(buf), bold, italic, False))
            buf.clear()

    i, L = 0, len(s)
    while i < L:
        c = s[i]
        if c == "\\" and i + 1 < L and s[i + 1] in _ESCAPABLE:
            buf.append(s[i + 1])
            i += 2
            continue
        if c == "`":
            n = len(_CODE_RUN.match(s, i).group(0))
            k = _find_code_close(s, i + n, n)
            if k >= 0:
                flush()
                content = s[i + n:k]
                if len(content) >= 2 and content[0] == " " and content[-1] == " " and content.strip():
                    content = content[1:-1]
                segs.append(Seg(content, bold, italic, True))
                i = k + n
                continue
            buf.append(s[i:i + n])
            i += n
            continue
        if s.startswith("**", i):
            if i + 2 < L and not s[i + 2].isspace():
                e = _find_close(s, i + 2, "**")
                if e > i + 2:
                    flush()
                    segs.extend(parse_inline(s[i + 2:e], True, italic))
                    i = e + 2
                    continue
            buf.append("**")
            i += 2
            continue
        if c == "*" and i + 1 < L and not s[i + 1].isspace():
            e = _find_close(s, i + 1, "*")
            if e > i + 1:
                flush()
                segs.extend(parse_inline(s[i + 1:e], bold, True))
                i = e + 1
                continue
        buf.append(c)
        i += 1
    flush()
    # benachbarte Segmente gleicher Formatierung zusammenfassen
    merged = []
    for sg in segs:
        if merged and not sg.code and not merged[-1].code and merged[-1][1:] == sg[1:]:
            merged[-1] = Seg(merged[-1].text + sg.text, sg.bold, sg.italic, False)
        else:
            merged.append(sg)
    return merged


def plain_text(s):
    """Markdown-Zeile → reiner Text (für Bildunterschriften, Tabellenköpfe, Alt-Texte)."""
    return "".join(sg.text for sg in parse_inline(s))


# ---------------------------------------------------------------------------
# Block-Parser
# ---------------------------------------------------------------------------
LIST_RE = re.compile(r"^( *)([-*+]|\d{1,3}[.)])[ \t]+(.*)$")
FIG_RE = re.compile(r"^\*?\[ABBILDUNG\s+(\d+\.\d+):\s*(.+?)\]\*?$")
QR_RE = re.compile(r"^\*?\[QR:\s*([a-zA-Z0-9_-]+)\s*\|\s*(.+?)\]\*?$")
HEAD_RE = re.compile(r"^(#{1,6})\s+(.*?)\s*#*\s*$")
TABLE_SEP_RE = re.compile(r"^\|?\s*:?-{2,}")
CHECK_RE = re.compile(r"^\[( |x|X)\]\s+")


def _split_row(line):
    s = line.strip()
    if s.startswith("|"):
        s = s[1:]
    if s.endswith("|") and not s.endswith("\\|"):
        s = s[:-1]
    # geschützte Pipes (\|) und Pipes in Code-Spans nicht als Trenner werten
    cells, cur, i, in_code = [], [], 0, 0
    while i < len(s):
        ch = s[i]
        if ch == "\\" and i + 1 < len(s) and s[i + 1] == "|":
            cur.append("|")
            i += 2
            continue
        if ch == "`":
            n = len(_CODE_RUN.match(s, i).group(0))
            if in_code == 0 and _find_code_close(s, i + n, n) >= 0:
                in_code = n
            elif in_code == n:
                in_code = 0
            cur.append(s[i:i + n])
            i += n
            continue
        if ch == "|" and not in_code:
            cells.append("".join(cur).strip())
            cur = []
        else:
            cur.append(ch)
        i += 1
    cells.append("".join(cur).strip())
    return cells


def parse_blocks(lines):
    """Markdown-Zeilen → flache Blockliste (dicts).

    Blocktypen: heading(level,text) · para(text) · hr · table(rows) · quote(paras) ·
    figure(num,desc,raw) · code(lines,lang,level) · li(text,level,ordered,number,checkbox) ·
    li_para(text,level). `level` bei code/li_para = Listenebene (None = außerhalb einer Liste).
    """
    blocks = []
    ctx = []  # offene Listenebenen: {"marker": int, "content": int, "ordered": bool}
    lines = [l.replace("\t", "    ").rstrip("\r\n") for l in lines]
    n = len(lines)
    i = 0

    def cont_level(indent):
        lvl = 0
        for k, c in enumerate(ctx):
            if indent >= c["content"] - 1:
                lvl = k
        return lvl

    while i < n:
        raw = lines[i]
        stripped = raw.strip()
        indent = len(raw) - len(raw.lstrip(" "))
        if not stripped:
            i += 1
            continue

        # Code-Fence (auch eingerückt)
        fm = re.match(r"^(`{3,}|~{3,})(.*)$", stripped)
        if fm:
            fence = fm.group(1)
            lang = fm.group(2).strip()
            code = []
            i += 1
            while i < n:
                s2 = lines[i].strip()
                if s2 and set(s2) == {fence[0]} and len(s2) >= len(fence):
                    break
                code.append(lines[i])
                i += 1
            i += 1  # schließende Fence
            ded = []
            for cl in code:
                lead = len(cl) - len(cl.lstrip(" "))
                ded.append(cl[min(lead, indent):])
            level = None
            if ctx and indent > 0:
                level = cont_level(indent)
                del ctx[level + 1:]
            else:
                ctx.clear()
            blocks.append({"type": "code", "lines": ded, "lang": lang, "level": level})
            continue

        # Tabelle
        if stripped.startswith("|") and i + 1 < n and TABLE_SEP_RE.match(lines[i + 1].strip()):
            rows = [_split_row(stripped)]
            i += 2
            while i < n and lines[i].strip().startswith("|"):
                rows.append(_split_row(lines[i]))
                i += 1
            ctx.clear()
            blocks.append({"type": "table", "rows": rows})
            continue

        # Listenpunkt
        m = LIST_RE.match(raw)
        if m and not FIG_RE.match(stripped) and not QR_RE.match(stripped):
            ind = len(m.group(1))
            marker = m.group(2)
            text = m.group(3).rstrip()
            ordered = marker[0].isdigit()
            new = {"marker": ind, "content": m.start(3), "ordered": ordered}
            while ctx and ind < ctx[-1]["marker"]:
                ctx.pop()
            if ctx and ind > ctx[-1]["marker"] and ind >= ctx[-1]["content"] - 1:
                ctx.append(new)  # Unterpunkt
            elif ctx:
                new["marker"] = ctx[-1]["marker"]
                ctx[-1] = new  # gleiche Ebene
            else:
                ctx.append(new)
            checkbox = None
            cm = CHECK_RE.match(text)
            if cm:
                checkbox = cm.group(1).lower() == "x"
                text = text[cm.end():]
            blocks.append({
                "type": "li", "text": text, "level": len(ctx) - 1, "ordered": ordered,
                "number": int(marker[:-1]) if ordered else None, "checkbox": checkbox,
            })
            i += 1
            continue

        # eingerückter Folgeabsatz innerhalb einer Liste
        if ctx and indent > 0:
            level = cont_level(indent)
            del ctx[level + 1:]
            txt = stripped[1:].strip() if stripped.startswith(">") else stripped
            blocks.append({"type": "li_para", "text": txt, "level": level})
            i += 1
            continue

        ctx.clear()

        hm = HEAD_RE.match(stripped) if indent < 4 else None
        if hm:
            blocks.append({"type": "heading", "level": len(hm.group(1)), "text": hm.group(2).strip()})
            i += 1
            continue

        if re.fullmatch(r"(-\s*){3,}|(\*\s*){3,}|(_\s*){3,}", stripped):
            blocks.append({"type": "hr"})
            i += 1
            continue

        if stripped.startswith(">"):
            paras, cur = [], []
            while i < n and lines[i].strip().startswith(">"):
                q = lines[i].strip()[1:].strip()
                if not q:
                    if cur:
                        paras.append(" ".join(cur))
                        cur = []
                elif LIST_RE.match(q):
                    if cur:
                        paras.append(" ".join(cur))
                    lm = LIST_RE.match(q)
                    cur = [("• " if not lm.group(2)[0].isdigit() else lm.group(2) + " ") + lm.group(3)]
                elif q.startswith("**") and q.endswith("**") and q.count("**") == 2:
                    if cur:
                        paras.append(" ".join(cur))
                        cur = []
                    paras.append(q)
                else:
                    cur.append(q)
                i += 1
            if cur:
                paras.append(" ".join(cur))
            blocks.append({"type": "quote", "paras": paras})
            continue

        fg = FIG_RE.match(stripped)
        if fg:
            blocks.append({"type": "figure", "num": fg.group(1), "desc": fg.group(2), "raw": stripped})
            i += 1
            continue

        qm = QR_RE.match(stripped)
        if qm:
            blocks.append({"type": "qr", "slug": qm.group(1), "desc": qm.group(2), "raw": stripped})
            i += 1
            continue

        blocks.append({"type": "para", "text": stripped})
        i += 1
    return blocks


def split_chapters(md_text):
    """Teilt das Gesamtmanuskript an H1-Überschriften (außerhalb von Code-Fences)."""
    chapters = []
    cur_title = "Titelei & Impressum"
    cur_lines = []
    in_code = False
    for line in md_text.splitlines():
        s = line.strip()
        if s.startswith("```") or s.startswith("~~~"):
            if not in_code:
                in_code = True
            elif set(s) <= {"`", "~"}:
                in_code = False
            cur_lines.append(line)
            continue
        if not in_code and s.startswith("# "):
            if cur_lines and any(l.strip() for l in cur_lines):
                chapters.append((cur_title, cur_lines))
            cur_title = s[2:].strip()
            cur_lines = [line]
        else:
            cur_lines.append(line)
    if cur_lines and any(l.strip() for l in cur_lines):
        chapters.append((cur_title, cur_lines))
    return chapters


if __name__ == "__main__":
    tests = [
        "**Beispiel A – Hervorhebung mit *kursivem Einschub*:** Fließtext",
        "Markdown-Codeblöcke (`` ```json `` … `` ``` ``) und ``raw.replace(/```json|```/g, \"\")``",
        "*kursiv mit **fett** drin* und `a*b` und Wildcard * bleibt",
        "Normal **fett** *kursiv* `code`",
    ]
    for t in tests:
        print(parse_inline(t))
