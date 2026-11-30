"""Prova de 2017 (313): as fontes não têm tabela de texto e o pdfplumber só vê (cid:N).
O pdftotext lê o código de cada glifo; o código é o índice na ordem-padrão de glifos
(Arial/Mac), então dá para recuperar a letra. Aqui cada letra do pdfplumber recebe o texto
certo, casando posição a posição com as palavras do pdftotext."""
import collections
import html
import re
import subprocess
import sys

sys.path.insert(0, "/home/claude/enem")
from cidfix import arial_glyph  # noqa: E402

_words = {}
_maps = {}


def _load(pdf):
    if pdf in _words:
        return
    out = subprocess.run(["pdftotext", "-bbox", pdf, "-"], capture_output=True, text=True).stdout
    pages = out.split("<page ")[1:]
    _words[pdf] = []
    for pg in pages:
        ws = []
        for m in re.finditer(r'<word xMin="([\d.]+)" yMin="([\d.]+)" xMax="([\d.]+)" yMax="([\d.]+)">(.*?)</word>', pg):
            ws.append((float(m.group(1)), float(m.group(2)), float(m.group(3)), float(m.group(4)), html.unescape(m.group(5))))
        _words[pdf].append(ws)


def _decode(ch):
    try:
        b = ch.encode("cp1252")[0]
    except UnicodeEncodeError:
        return None
    return arial_glyph(b)


def build_map(pdf, pages):
    """(fonte, texto do pdfplumber) -> letra certa, aprendido de todas as páginas."""
    if pdf in _maps:
        return _maps[pdf]
    _load(pdf)
    votes = collections.defaultdict(collections.Counter)
    cidfonts = collections.Counter()
    allf = collections.Counter()
    for p in pages:
        for c in p.chars:
            allf[c["fontname"]] += 1
            if c["text"].startswith("(cid:"):
                cidfonts[c["fontname"]] += 1
    bad = {f for f in allf if cidfonts[f] >= allf[f] * 0.3}
    for pi, p in enumerate(pages):
        ws = _words[pdf][pi] if pi < len(_words[pdf]) else []
        chars = [c for c in p.chars if c["fontname"] in bad]
        for x0, y0, x1, y1, t in ws:
            inside = [c for c in chars if x0 - 0.5 <= (c["x0"] + c["x1"]) / 2 <= x1 + 0.5 and y0 - 1 <= (c["top"] + c["bottom"]) / 2 <= y1 + 1]
            inside.sort(key=lambda c: c["x0"])
            if len(inside) != len(t):
                continue
            for c, ch in zip(inside, t):
                d = _decode(ch)
                if d:
                    votes[(c["fontname"], c["text"])][d] += 1
    mp = {k: v.most_common(1)[0][0] for k, v in votes.items()}
    # fontes de algarismos com glifos em sequência (0..9): completa o que o pdftotext perdeu
    byfont = collections.defaultdict(dict)
    for (fn, t), ch in mp.items():
        m = re.fullmatch(r"\(cid:(\d+)\)", t)
        if m and ch.isdigit():
            byfont[fn][int(m.group(1))] = int(ch)
    for fn, dm in byfont.items():
        offs = collections.Counter(cid - d for cid, d in dm.items())
        o, n = offs.most_common(1)[0]
        if n >= 6:
            for d in range(10):
                mp[(fn, f"(cid:{d + o})")] = str(d)
    # PAS 2 / 2017: na fonte principal os parênteses vêm como "1" e "2" crus (os algarismos
    # verdadeiros têm outros códigos). Se a fonte já tem "1" e "2" vindos de outros códigos, são parênteses.
    for fn in bad:
        vals = {v for (f, t), v in mp.items() if f == fn and t not in ("1", "2")}
        if "1" in vals and "2" in vals:
            mp.setdefault((fn, "1"), "(")
            mp.setdefault((fn, "2"), ")")
    _maps[pdf] = (mp, bad)
    return _maps[pdf]


_all_pages = {}


def fix_page(pdf, pi, page):
    if pdf not in _all_pages:
        import pdfplumber

        _all_pages[pdf] = pdfplumber.open(pdf).pages
    mp, bad = build_map(pdf, _all_pages[pdf])
    for c in page.chars:
        if c["fontname"] in bad:
            k = (c["fontname"], c["text"])
            if k in mp:
                c["text"] = mp[k]
