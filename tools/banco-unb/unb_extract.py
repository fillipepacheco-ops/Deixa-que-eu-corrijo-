"""
Extrai uma prova do PAS 1 (UnB/Cebraspe): itens (tipos A, B, C e D), seus textos-base
compartilhados e figuras.

    python3 pas_extract.py ANO PROVA.pdf SAIDA

Saída: SAIDA/ANO.json  {"groups": [{"id", "st"}], "items": [{"n", "lang", "g", "st", "op"}]}
       SAIDA/img/ANO/*.png
O texto usa a mesma marcação do banco do ENEM: _{} ^{} e [[img:/banco/pas/ANO/arq.png|mm]].
"""
import collections
import json
import os
import re
import subprocess
import sys

import numpy as np
import pdfplumber
from PIL import Image

YEAR, PDF, OUT = sys.argv[1], sys.argv[2], sys.argv[3]
DPI = 200
IMG_DIR = os.path.join(OUT, "img", YEAR)
os.makedirs(IMG_DIR, exist_ok=True)
CACHE = f"/tmp/unb_pages/{YEAR}"
os.makedirs(CACHE, exist_ok=True)

pdf = pdfplumber.open(PDF)
pages = pdf.pages

# ---------------------------------------------------------------- texto "embaralhado" (2017)
FIX = None
if os.environ.get("PAS_FIX"):
    sys.path.insert(0, os.path.dirname(__file__))
    from pas_fix313 import fix_page as FIX  # noqa: E402

if FIX:
    for _i, _p in enumerate(pages):
        FIX(PDF, _i, _p)

# ---------------------------------------------------------------- números de item desenhados (2016)
# Em algumas provas o número do item é um glifo único (caixinha com o número) sem código de
# texto: (cid:2) = 1, (cid:3) = 2... Vira o número, no tamanho do texto.
_cidf = collections.Counter()
_digf = collections.Counter()
_allf = collections.Counter()
for p in pages:
    for c in p.chars:
        _allf[c["fontname"]] += 1
        m = re.fullmatch(r"\(cid:(\d+)\)", c["text"])
        if m:
            _cidf[c["fontname"]] += 1
            if 2 <= int(m.group(1)) <= 11:
                _digf[c["fontname"]] += 1
NUMGLYPH = {f for f, n in _cidf.items() if n >= 20 and n >= _allf[f] * 0.9 and _digf[f] >= n * 0.97}
for p in pages:
    for c in p.chars:
        if c["fontname"] in NUMGLYPH:
            m = re.fullmatch(r"\(cid:(\d+)\)", c["text"])
            if m and 2 <= int(m.group(1)) <= 11:
                c["text"] = "0" if m.group(1) == "11" else str(int(m.group(1)) - 1)
                c["numglyph"] = True

# fonte só de algarismos, um pouco menor que o texto (número do item em 2015): conta como texto normal
_dg = collections.Counter()
_tot = collections.Counter()
for p in pages:
    for c in p.chars:
        if c["text"].strip():
            _tot[(c["fontname"], round(c["size"], 1))] += 1
            if c["text"].isdigit():
                _dg[(c["fontname"], round(c["size"], 1))] += 1
NUMFONT = {k for k, n in _dg.items() if n >= 40 and n >= _tot[k] * 0.9 and 7 <= k[1] < 9.6}
for p in pages:
    for c in p.chars:
        if (c["fontname"], round(c["size"], 1)) in NUMFONT:
            c["numglyph"] = True

# ---------------------------------------------------------------- fontes de referência
_fc = collections.Counter()
_sz = collections.Counter()
for p in pages[1:]:
    for c in p.chars:
        _fc[c["fontname"]] += 1
        _sz[round(c["size"], 1)] += 1
BODY_FONT = _fc.most_common(1)[0][0]
BODY_SIZE = _sz.most_common(1)[0][0]


def render(pi):
    f = f"{CACHE}/p{pi:03d}.png"
    if not os.path.exists(f):
        subprocess.run(["pdftoppm", "-r", str(DPI), "-png", "-f", str(pi + 1), "-l", str(pi + 1), "-singlefile", PDF, f[:-4]], check=True)
    return Image.open(f).convert("RGB")


_render_cache = {}


def page_img(pi):
    if pi not in _render_cache:
        if len(_render_cache) > 3:
            _render_cache.pop(next(iter(_render_cache)))
        _render_cache[pi] = render(pi)
    return _render_cache[pi]


# ---------------------------------------------------------------- linhas
NOISE = re.compile(
    r"^(-+ ?PROVA DE CONHECIMENTOS|CESPE|CEBRASPE|Subprograma|Caderno|Espaço livre|RASCUNHO|Rascunho|-- ?PARTE|–\s*\d+\s*–|-\s*\d+\s*-|\d+$)",
)
RASC = re.compile(r"^O (espaço|gráfico|quadro|campo|diagrama) reservado (acima|anteriormente|a seguir)? ?é de uso opcional")
HEADER_FRAG = re.compile(r"^(-+\s*PART|Sucata Página)")


def build_lines(chars, x_left, x_right):
    """Linhas de uma coluna, com índices (_{}) e expoentes (^{}) pelo tamanho/posição das letras."""
    chars = [c for c in chars if c["text"] not in ("­",)]
    if not chars:
        return []
    big = [c for c in chars if c["size"] >= BODY_SIZE * 0.82 or c["text"].strip() == "" or c.get("numglyph")]
    small = [c for c in chars if c not in big]
    lines = []
    for c in sorted(big, key=lambda c: (round(c["bottom"]), c["x0"])):
        for L in lines:
            if abs(L["base"] - c["bottom"]) < 2.2 and c["text"].strip():
                L["chars"].append(c)
                break
            if abs(L["base"] - c["bottom"]) < 2.2 and not c["text"].strip():
                L["chars"].append(c)
                break
        else:
            if c["text"].strip():
                lines.append({"base": c["bottom"], "chars": [c]})
    for L in lines:
        cs = [c for c in L["chars"] if c["text"].strip()]
        L["top"] = min(c["top"] for c in cs)
        L["base"] = sorted(c["bottom"] for c in cs)[len(cs) // 2]
        L["size"] = sorted(c["size"] for c in cs)[len(cs) // 2]
    # letras pequenas: índice/expoente de uma linha ou linha própria (fonte, legenda)
    rest = []
    for c in small:
        best = None
        for L in lines:
            if c["x0"] < min(x["x0"] for x in L["chars"]) - 30 or c["x0"] > max(x["x1"] for x in L["chars"]) + 30:
                continue
            if L["top"] - 4 <= (c["top"] + c["bottom"]) / 2 <= L["base"] + 3.5:
                d = abs((c["top"] + c["bottom"]) / 2 - (L["top"] + L["base"]) / 2)
                if best is None or d < best[0]:
                    best = (d, L)
        if best:
            best[1]["chars"].append(c)
        else:
            rest.append(c)
    small_lines = []
    for c in sorted(rest, key=lambda c: (round(c["bottom"]), c["x0"])):
        for L in small_lines:
            if abs(L["base"] - c["bottom"]) < 1.5:
                L["chars"].append(c)
                break
        else:
            small_lines.append({"base": c["bottom"], "chars": [c]})
    for L in small_lines:
        L["top"] = min(c["top"] for c in L["chars"])
        L["size"] = max(c["size"] for c in L["chars"])
        L["small"] = True
    out = []
    for L in lines + small_lines:
        cs = sorted(L["chars"], key=lambda c: c["x0"])
        # número de linha na margem (dígitos pequenos antes do texto): vira expoente no começo
        lead = ""
        if not L.get("small"):
            vis0 = [c for c in cs if c["text"].strip()]
            k = 0
            while k < len(vis0) and vis0[k]["text"].isdigit() and vis0[k]["size"] < L["size"] * 0.82 and not vis0[k].get("numglyph"):
                k += 1
            if 0 < k < len(vis0) and vis0[k]["x0"] - vis0[k - 1]["x1"] > 2.5:
                lead = "^{" + "".join(c["text"] for c in vis0[:k]) + "}"
                drop_ids = {id(c) for c in vis0[:k]}
                cs = [c for c in cs if id(c) not in drop_ids]
        txt = lead
        prev = None
        mode = ""
        for c in cs:
            t = c["text"]
            if not t.strip():
                if txt and not txt.endswith(" "):
                    txt += " "
                prev = c
                continue
            m = ""
            if not L.get("small") and c["size"] < L["size"] * 0.82 and not c.get("numglyph"):
                mid = (c["top"] + c["bottom"]) / 2
                m = "^" if c["bottom"] < L["base"] - 1.2 or mid < L["base"] - L["size"] * 0.55 else "_"
            gap = c["x0"] - prev["x1"] if prev is not None else 0
            if prev is not None and gap > c["size"] * 0.2 and not txt.endswith(" ") and not m:
                txt += " "
            if m != mode:
                if mode:
                    txt += "}"
                if m:
                    if txt.endswith(" ") and gap < c["size"] * 0.2:
                        txt = txt[:-1]
                    txt += m + "{"
                mode = m
            txt += t
            prev = c
        if mode:
            txt += "}"
        txt = re.sub(r"\s+", " ", txt).strip()
        txt = re.sub(r"_\{\\t/(\d+)\s*\}", r"^{\1}", txt)
        txt = re.sub(r"\\t/(\d+)", r"^{\1}", txt)
        txt = re.sub(r"\^\{\s*\}|_\{\s*\}", "", txt)
        vis = [c for c in cs if c["text"].strip()]
        out.append(
            {
                "text": txt,
                "x0": min(c["x0"] for c in vis),
                "x1": max(c["x1"] for c in vis),
                "top": min(c["top"] for c in vis),
                "bottom": max(c["bottom"] for c in vis),
                "size": L["size"],
                "font0": vis[0]["fontname"],
                "first": vis[0],
                "small": bool(L.get("small")),
                "chars": vis,
            }
        )
    out.sort(key=lambda l: (l["top"], l["x0"]))
    return out


# ---------------------------------------------------------------- figuras
def graphic_boxes(p):
    objs = []
    W, H = p.width, p.height
    for im in p.images:
        x0, t, x1, b = im["x0"], im["top"], im["x1"], im["bottom"]
        if x1 - x0 > 12 and b - t > 12:
            objs.append([x0, t, x1, b, "img"])
    def invisible(o):
        if o.get("stroke"):
            return False
        col = o.get("non_stroking_color")
        if not o.get("fill"):
            return True
        if isinstance(col, (int, float)):
            col = (col,)
        if col is None:
            return False
        try:
            vals = [float(v) for v in col]
        except (TypeError, ValueError):
            return False
        if len(vals) == 4:  # CMYK: branco = tudo 0
            return all(v <= 0.03 for v in vals)
        return all(v >= 0.97 for v in vals)

    for o in p.rects + p.curves + p.lines:
        if o["object_type"] != "line" and invisible(o):
            continue
        x0, t, x1, b = o["x0"], o["top"], o["x1"], o["bottom"]
        if t < 30 or b > H - 25:
            continue
        if x1 - x0 > W * 0.85 or b - t > H * 0.55:  # réguas, divisória das colunas, moldura da página
            continue
        objs.append([x0, t, x1, b, "vec"])
    # agrupa o que se toca
    groups = []
    for o in objs:
        groups.append([o[0], o[1], o[2], o[3], o[4] == "img", 1])
    changed = True
    while changed:
        changed = False
        out = []
        for g in groups:
            for h in out:
                if g[0] <= h[2] + 5 and h[0] <= g[2] + 5 and g[1] <= h[3] + 5 and h[1] <= g[3] + 5:
                    h[0], h[1], h[2], h[3] = min(h[0], g[0]), min(h[1], g[1]), max(h[2], g[2]), max(h[3], g[3])
                    h[4] = h[4] or g[4]
                    h[5] += g[5]
                    changed = True
                    break
            else:
                out.append(g)
        groups = out
    # cabeçalho e rodapé (réguas com o nome da prova, página, caderno)
    groups = [g for g in groups if not ((g[1] < 55 or g[3] > H - 45) and g[3] - g[1] < 30)]
    return [g for g in groups if g[2] - g[0] > 14 and g[3] - g[1] > 10]


def ink(pi, box):
    im = page_img(pi)
    s = DPI / 72
    x0, t, x1, b = [int(v * s) for v in box[:4]]
    a = np.asarray(im.crop((max(0, x0), max(0, t), x1, b)).convert("L"))
    return float((a < 200).mean()) if a.size else 0.0


crop_n = collections.Counter()


def save_crop(pi, box, name):
    im = page_img(pi)
    s = DPI / 72
    pad = 2
    x0, t, x1, b = box
    region = im.crop((int((x0 - pad) * s), int((t - pad) * s), int((x1 + pad) * s), int((b + pad) * s)))
    a = np.asarray(region.convert("L")).copy()
    if b - t < 40:
        # linha recortada: tira lascas das linhas vizinhas cortadas na borda de cima/baixo
        rows = (a < 200).any(axis=1)
        runs, st = [], None
        for i, v in enumerate(list(rows) + [False]):
            if v and st is None:
                st = i
            elif not v and st is not None:
                runs.append((st, i))
                st = None
        rgb = np.asarray(region).copy()
        if len(runs) > 1 and runs[0][0] <= 1 and runs[0][1] - runs[0][0] < 14:
            a[: runs[1][0]] = 255
            rgb[: runs[1][0]] = 255
        if len(runs) > 1 and runs[-1][1] >= len(rows) - 1 and runs[-1][1] - runs[-1][0] < 14:
            a[runs[-2][1]:] = 255
            rgb[runs[-2][1]:] = 255
        region = Image.fromarray(rgb)
    ys, xs = np.where(a < 235)
    if len(xs):
        region = region.crop((max(0, xs.min() - 6), max(0, ys.min() - 6), min(a.shape[1], xs.max() + 7), min(a.shape[0], ys.max() + 7)))
    crop_n[name] += 1
    fn = f"{name}-{crop_n[name]}.png"
    region.save(os.path.join(IMG_DIR, fn))
    wmm = round(region.size[0] / s * 25.4 / 72, 1)
    return f"[[img:/banco/unb/{YEAR}/{fn}|{wmm}]]"


# ---------------------------------------------------------------- fórmulas sem texto
_OK = re.compile(r"[\u0020-\u024F\u0370-\u03FF\u2010-\u2027\u2030-\u205E\u2070-\u209F\u20AC\u2100-\u214F\u2190-\u21FF\u2200-\u22FF\u00B0-\u00BF\u2022°ºª·•–—’‘“”…√∙×÷±≤≥≠≈∞→←↔⇌]")
_FONT_STATS = collections.defaultdict(lambda: [0, 0])
for _p in pages:
    for _c in _p.chars:
        st = _FONT_STATS[_c["fontname"]]
        st[0] += 1
        if re.fullmatch(r"[!-/:-@\[-`{-~]|\(cid:\d+\)", _c["text"]):
            st[1] += 1
# fontes de símbolos com codificação própria: quase só "pontuação" e poucas letras no caderno todo
GARBLE_FONTS = {f for f, (n, k) in _FONT_STATS.items() if n >= 3 and k / n >= 0.45 and f != BODY_FONT
                and not re.search(r"Cambria|Math", f)}


def broken_math(l, colL, colR, pi):
    """A linha tem símbolos que não saem como texto (fonte de fórmula, alfabeto matemático, glifo sem código)
    ou tinta sem letra por cima (símbolo desenhado)? Então vira recorte."""
    cs = l["chars"]
    for c in cs:
        t = c["text"]
        if not t.strip():
            continue
        if c["fontname"] in GARBLE_FONTS and not t.isdigit():
            return True
        o = ord(t[0]) if len(t) == 1 else 0
        if 0x1D400 <= o <= 0x1D7FF or o in (0x20D7, 0x20D1, 0x0302, 0x0303) or (o and not _OK.match(t) and not (0xC0 <= o <= 0x17F)):
            return True
    # tinta descoberta: colunas com traço vertical de bom tamanho que nenhuma letra cobre
    s = DPI / 72
    im = page_img(pi)
    x0, t, x1, b = l["x0"], l["top"], l["x1"], l["bottom"]
    a = np.asarray(im.crop((int(x0 * s), int(t * s), int(x1 * s) + 1, int(b * s) + 1)).convert("L")) < 150
    if not a.size:
        return False
    cover = np.zeros(a.shape[1], bool)
    for c in cs:
        cover[max(0, int((c["x0"] - x0) * s) - 2): int((c["x1"] - x0) * s) + 3] = True
    tall = a.sum(axis=0) >= max(4, a.shape[0] * 0.35)
    loose = tall & ~cover
    # ignora pedacinhos (borda de caixa, sublinhado)
    run, best = 0, 0
    for v in loose:
        run = run + 1 if v else 0
        best = max(best, run)
    r = best >= 4 * s
    return r


# ---------------------------------------------------------------- elementos da prova, em ordem de leitura
NUM_FONTS = collections.Counter()


def is_item_start(L, colL):
    if L["small"] and L["size"] < 7.5:
        return None
    if not -6 <= L["x0"] - colL <= 12:
        return None
    m = re.match(r"^(\d{1,3})\s+\S", L["text"])
    if m and L["font0"] != BODY_FONT:
        return int(m.group(1))
    m = re.match(r"^\(cid:(\d+)\)\s*\S", L["text"])
    if m and L["font0"] != BODY_FONT:
        return int(m.group(1)) - 1
    return None


OPT_FONTS = None
OPT_INDS = None


def opt_letter(L):
    m = re.match(r"^([A-E])(?:\s+\S|$)", L["text"])
    if m and OPT_INDS and not any(abs((L["x0"] - L["colL"]) - i) <= 3 for i in OPT_INDS):
        return None
    vis = [c for c in L["chars"] if c["text"].strip()]
    if m and len(vis) > 1 and vis[1]["fontname"] == vis[0]["fontname"]:
        return None  # "A corrida…": a letra da alternativa vem em fonte própria
    if m and L["font0"] != BODY_FONT and (OPT_FONTS is None or L["font0"] in OPT_FONTS):
        return m.group(1)
    return None


elements = []  # (kind, data)
lang = None
for pi, p in enumerate(pages):
    W, H = p.width, p.height
    mid = W / 2
    chars = [c for c in p.chars if 32 < c["top"] < H - 30]
    gboxes = graphic_boxes(p)
    # faixas "PARTE II" / "PARTE I – LÍNGUA ..." que atravessam as colunas: dividem a página
    headers = []
    words = p.extract_words()
    for w in words:
        if w["text"] == "PARTE" or re.fullmatch(r"-*PARTE", w["text"]):
            band = (w["top"] - 1.5, w["bottom"] + 1.5)
            btxt = " ".join(x["text"] for x in words if band[0] <= x["top"] <= band[1])
            if re.search(r"PARTE\s*[–-]?\s*(I{1,2}|1|2)\b", btxt) and not any(abs(h[0] - band[0]) < 3 for h in headers):
                headers.append((band[0], band[1], btxt))
    headers.sort()
    ranges = []
    y = 0
    for b0, b1, btxt in headers:
        ranges.append((y, b0, None))
        ranges.append((b0, b1, btxt))
        y = b1
    ranges.append((y, H + 1, None))
    all_chars, all_g = chars, gboxes
    for r0, r1, btxt in ranges:
        if btxt is not None:
            elements.append(("section", {"text": btxt, "pi": pi, "top": r0}))
            continue
        chars = [c for c in all_chars if r0 <= c["top"] < r1]
        gboxes = [g for g in all_g if r0 <= (g[1] + g[3]) / 2 < r1 and not (g[3] - g[1] < 40 and any(g[1] < hb1 and g[3] > hb0 for hb0, hb1, _ in headers))]
        # faixas da página: duas colunas ou texto de largura inteira (ex.: última página)
        rows = collections.OrderedDict()
        for c in sorted(chars, key=lambda c: c["top"]):
            if c["text"].strip():
                rows.setdefault(round(c["top"] / 4), []).append(c)
        keys = list(rows)
        full = [any(c["x0"] < mid + 4 and c["x1"] > mid - 4 for c in rows[k]) for k in keys]
        smooth = []
        for i in range(len(keys)):
            win = full[max(0, i - 3): i + 4]
            smooth.append(sum(win) * 2 > len(win))
        segs = []
        for k, f in zip(keys, smooth):
            y = min(c["top"] for c in rows[k])
            if segs and segs[-1][2] == f:
                segs[-1][1] = y
            else:
                segs.append([y, y, f])
        bounds = []
        for i, (y0, y1, f) in enumerate(segs):
            lo = 0 if i == 0 else (segs[i - 1][1] + y0) / 2
            hi = H if i == len(segs) - 1 else (y1 + segs[i + 1][0]) / 2
            bounds.append((lo, hi, f))
        if not bounds:
            bounds = [(0, H, False)]
        cols = []
        for lo, hi, f in bounds:
            band_chars = [c for c in chars if lo <= c["top"] < hi]
            band_figs = [g for g in gboxes if lo <= (g[1] + g[3]) / 2 < hi]
            sides = [(0, W)] if f else [(0, mid), (mid, W)]
            for sx0, sx1 in sides:
                cc = [c for c in band_chars if sx0 <= (c["x0"] + c["x1"]) / 2 < sx1]
                lines = [l for l in build_lines(cc, sx0, sx1) if l["text"]]
                if not lines:
                    continue
                xs = collections.Counter(round(l["x0"]) for l in lines if not l["small"])
                colL = min(x for x, n in xs.most_common(4)) if xs else lines[0]["x0"]
                # margem da coluna medida na página toda (faixas pequenas enganam)
                side_x = sorted(c["x0"] for c in all_chars if c["text"].strip() and (f or (sx0 <= (c["x0"] + c["x1"]) / 2 < sx1)))
                if side_x:
                    colL = min(colL, side_x[int(len(side_x) * 0.01)])
                colR = max(l["x1"] for l in lines)
                figs = [g for g in band_figs if sx0 <= (g[0] + g[2]) / 2 < sx1]
                cols.append((lines, figs, colL, colR))
        for side, col in enumerate(cols):
            if not col[0]:
                continue
            lines, figs, colL, colR = col
            # descarta caixas de texto do cabeçalho, grades de resposta e espaços de rascunho
            keep = []
            for g in figs:
                inside = [l for l in lines if l["x0"] >= g[0] - 2 and l["x1"] <= g[2] + 2 and l["top"] >= g[1] - 2 and l["bottom"] <= g[3] + 2]
                txt = " ".join(l["text"] for l in inside)
                nums = [l for l in inside if re.fullmatch(r"\d{1,2}", l["text"])]
                if re.search(r"PARTE|LÍNGUA|L[ÍI]NGUA", txt) and g[3] - g[1] < 40:
                    continue
                if len(nums) >= 4 and len(nums) >= len(inside) - 1:
                    for l in inside:
                        l["drop"] = True
                    continue  # grade do tipo D
                over = " ".join(l["text"] for l in lines if l["x0"] < g[2] and l["x1"] > g[0] and l["top"] < g[3] and l["bottom"] > g[1])
                if re.search(r"RASCUNHO|Rascunho", txt + " " + over) and g[3] - g[1] < 30:
                    for l in lines:
                        if re.search(r"RASCUNHO|Rascunho", l["text"]) and l["top"] < g[3] and l["bottom"] > g[1]:
                            l["drop"] = True
                    continue
                if re.search(r"RASCUNHO|Rascunho", txt) or (not g[4] and g[2] - g[0] > 120 and g[3] - g[1] > 80 and ink(pi, g) < 0.012):
                    for l in inside:
                        l["drop"] = True
                    continue
                if not g[4] and g[5] <= 2 and (g[3] - g[1] < 4 or g[2] - g[0] < 4):
                    continue  # traço solto
                if not g[4] and g[3] - g[1] < 16 and g[2] - g[0] > 120:
                    continue  # régua ou etiqueta (ex.: "RASCUNHO" com traço)
                # moldura em volta de texto corrido (caixa de destaque): texto continua texto
                if not g[4] and inside and sum(len(l["text"]) for l in inside) > 250 and g[5] <= 4:
                    continue
                for l in inside:
                    l["fig"] = True
                keep.append(g)
            # fórmulas que o texto não representa bem (símbolos sem código, frações empilhadas)
            for i, l in enumerate(lines):
                if l.get("fig") or l.get("drop"):
                    continue
                if ("(cid:" in l["text"] and not re.fullmatch(r"\(cid:\d+\)\s*\S.*", l["text"]) or ("(cid:" in l["text"] and l["text"].count("(cid:") > 1)) or broken_math(l, colL, colR, pi):
                    # a linha tem símbolos sem código de texto: vira imagem (o número do item fica fora dela)
                    vis = l["chars"]
                    if re.match(r"^\d{1,3}\s", l["text"]) and l["font0"] != BODY_FONT:
                        k = 0
                        while k < len(vis) and vis[k]["text"].isdigit():
                            k += 1
                        vis = vis[k:]
                    elif re.match(r"^[A-E]\s", l["text"]) and l["font0"] != BODY_FONT and len(vis) > 1 and vis[1]["x0"] - vis[0]["x1"] > 2:
                        vis = vis[1:]  # letra da alternativa fica como texto
                    if not vis:
                        continue
                    box = [min(c["x0"] for c in vis), l["top"], l["x1"], l["bottom"]]
                    for m in lines:
                        if m is l or m.get("fig") or is_item_start(m, colL) is not None or m.get("cidimg") or (re.match(r"^[A-E](\s|$)", m["text"]) and m["font0"] != BODY_FONT):
                            continue
                        if m["x0"] < box[2] and m["x1"] > box[0] and (abs(m["top"] - box[3]) < 3 or abs(box[1] - m["bottom"]) < 3) and (m["x1"] - m["x0"]) < (colR - colL) * 0.6:
                            box = [min(box[0], m["x0"]), min(box[1], m["top"]), max(box[2], m["x1"]), max(box[3], m["bottom"])]
                            m["fig"] = True
                    l["cidimg"] = box
            for l in lines:
                if is_item_start(l, colL) is not None:
                    l["itemstart"] = True
            # frações empilhadas: linhas curtas coladas verticalmente
            for i in range(1, len(lines)):
                a, b = lines[i - 1], lines[i]
                if a.get("fig") or b.get("fig") or a.get("drop") or b.get("drop") or a.get("itemstart") or b.get("itemstart") or a.get("cidimg") or b.get("cidimg"):
                    continue
                short = lambda l: (l["x1"] - l["x0"]) < (colR - colL) * 0.45 and l["x0"] > colL + 25
                mathy = lambda l: bool(re.search(r"[=+−×÷/]|\d", l["text"])) or len(l["text"]) <= 4
                if b["top"] - a["bottom"] < 1.2 and a["x0"] < b["x1"] and b["x0"] < a["x1"] and (short(a) or short(b)) and mathy(a) and mathy(b):
                    box = [min(a["x0"], b["x0"]), a["top"], max(a["x1"], b["x1"]), b["bottom"]]
                    for m in lines:
                        if m is not a and m is not b and not m.get("fig") and m["x0"] < box[2] and m["x1"] > box[0] and (abs(m["top"] - box[3]) < 2 or abs(box[1] - m["bottom"]) < 2):
                            box = [min(box[0], m["x0"]), min(box[1], m["top"]), max(box[2], m["x1"]), max(box[3], m["bottom"])]
                            m["fig"] = True
                    a["fig"] = b["fig"] = True
                    a["formula"] = box
            # frações em várias linhas (numerador, "P(t) =", denominador): linhas curtas, recuadas e coladas
            run = []
            def close_run(run):
                if len(run) >= 2:
                    box = [min(l["x0"] for l in run), min(l["top"] for l in run), max(l["x1"] for l in run), max(l["bottom"] for l in run)]
                    for l in run:
                        l["fig"] = True
                    run[0]["formula"] = box
            for l in sorted(lines, key=lambda l: l["top"]):
                ok = (not l.get("fig") and not l.get("drop") and not l.get("itemstart") and not l.get("cidimg")
                      and not (re.match(r"^[A-E](\s|$)", l["text"]) and l["font0"] != BODY_FONT) and (l["x1"] - l["x0"]) < (colR - colL) * 0.5 and l["x0"] > colL + 25
                      and bool(re.search(r"[=+−×÷/^_]|\d", l["text"])) and len(l["text"]) < 40)
                if ok and run and l["top"] - max(m["bottom"] for m in run) < 3.5:
                    run.append(l)
                else:
                    close_run(run)
                    run = [l] if ok else []
            close_run(run)
            seq = []
            for l in lines:
                if l.get("drop"):
                    continue
                if l.get("formula"):
                    seq.append(("fig", {"pi": pi, "box": l["formula"], "top": l["formula"][1], "x0": l["formula"][0], "formula": True}))
                    continue
                if l.get("fig"):
                    continue
                seq.append(("line", l))
            for g in keep:
                seq.append(("fig", {"pi": pi, "box": g[:4], "top": g[1], "x0": g[0], "mid": (g[1] + g[3]) / 2}))
            seq.sort(key=lambda e: (e[1].get("mid", e[1]["top"]), e[1]["x0"]))
            for kind, d in seq:
                d["pi"] = pi
                d["colL"] = colL
                d["colR"] = colR
                elements.append((kind, d))

_nf = collections.Counter((d["font0"], round(d["size"], 1)) for k, d in elements if k == "line" and is_item_start(d, d["colL"]) is not None)
ITEM_FONTS = {k for k, n in _nf.items() if n >= 8} or set(_nf)
_of = collections.Counter(d["font0"] for k, d in elements if k == "line" and re.match(r"^[A-D]\s+\S", d["text"]) and d["font0"] != BODY_FONT and 8 <= d["x0"] - d["colL"] <= 34)
OPT_FONTS = {f for f, n in _of.items() if n >= 3} or set(_of)
_oi = collections.Counter(round(d["x0"] - d["colL"]) for k, d in elements if k == "line" and re.match(r"^[A-D]\s+\S", d["text"]) and d["font0"] in OPT_FONTS)
OPT_INDS = {i for i, n in _oi.items() if n >= 2}

# ---------------------------------------------------------------- monta grupos e itens
groups = []  # {"id", "parts": [...]} parts = strings/figs
items = []
cur_group = None
cur_item = None
cur_opt = None
section = None  # i / e / f / None
expect = None
in_rasc = False
skip_title = False


def new_group():
    g = {"id": len(groups) + 1, "parts": [], "items": []}
    groups.append(g)
    return g


def add_text(parts, L, colR):
    parts.append(("line", L, colR))


LANG = [("INGLESA", "i"), ("ESPANHOLA", "e"), ("FRANCESA", "f")]
pending = []  # linhas centralizadas/figuras logo depois de um item: do item ou de um texto novo?


def item_target():
    return cur_item["op"][cur_opt] if cur_opt else cur_item["parts"]


def flush_to_item():
    global pending
    if cur_item is not None:
        item_target().extend(pending)
    pending = []


def start_group():
    global cur_group, cur_item, cur_opt, pending
    cur_group = new_group()
    cur_item = None
    cur_opt = None
    cur_group["parts"].extend(pending)
    pending = []


def continues_item(d):
    """A linha continua o item aberto (recuo do item ou da alternativa)?"""
    if cur_item.get("closed"):
        return None
    ind = d["x0"] - d["colL"]
    if cur_opt is not None and ind >= cur_item.get("opt_x", 20) - 3 and ind < cur_item.get("opt_x", 20) + 6:
        last = next((x[1] for x in reversed(cur_item["op"][cur_opt]) if x[0] == "line"), cur_item["op"][cur_opt][-1][1])
        same = last["pi"] == d["pi"] and last["colL"] == d["colL"]
        full = last.get("x1", 0) >= last.get("colR", 0) - 15
        if re.search(r"[.!?]$", last.get("text", "")) and not full:
            return None  # a alternativa terminou (frase acabada antes da margem)
        if (same and d["top"] - last.get("bottom", d["top"]) < max(6, d["size"] * 0.9)) or (not same and full and not re.search(r"[.!?]$", last.get("text", ""))):
            return "opt"
        return None
    lastl = next((x[1] for x in reversed(cur_item["parts"]) if x[0] == "line"), None)
    if cur_opt is None and lastl is not None and cur_item["indent"] is not None and ind >= cur_item["indent"] - 2 and lastl["pi"] == d["pi"] and (
        not re.search(r"[.!?]$", lastl["text"]) or re.match(r"^[•–\-]", d["text"])
    ) and lastl["colL"] == d["colL"] and 0 <= d["top"] - lastl["bottom"] < max(6, d["size"] * 0.9):
        return "item"  # recuo interno (lista, citação) colado ao item
    if cur_opt is not None:
        return None  # depois das alternativas, só continua a alternativa
    if ind > 8 and (cur_item["indent"] is None and ind < 26 or cur_item["indent"] is not None and abs(ind - cur_item["indent"]) < 2.5):
        last = next((x[1] for x in reversed(cur_item["parts"]) if x[0] == "line"), None)
        if last is not None and not (last["pi"] == d["pi"] and last["colL"] == d["colL"]) and cur_opt is None and (
            re.search(r"[.!?]$", last["text"]) or last["x1"] < last["colR"] - 15
        ):
            return None  # item já terminou na coluna anterior
        return "item"
    return None


for kind, d in elements:
    if kind == "section":
        u = d["text"].upper()
        pending = []
        cur_item = None
        cur_group = None
        cur_opt = None
        if re.search(r"PARTE\s*[–-]?\s*(II|2)\b", u):
            section = None
            expect = 11
        else:
            for k, v in LANG:
                if k in u:
                    section = v
            expect = 1
        continue
    if kind == "line":
        t = d["text"]
        if in_rasc:
            if re.search(r"Respostas\.?$", t):
                in_rasc = False
            continue
        if RASC.match(t):
            in_rasc = not re.search(r"Respostas\.?$", t)
            if cur_item is not None:
                cur_item["closed"] = True  # depois do rascunho, o item acabou
            continue
        if re.search(r"PARTE\s+(I|1)\b.*L[ÍI]NGUA|L[ÍI]NGUA\s+(INGLESA|ESPANHOLA|FRANCESA)", t.upper()):
            for k, v in LANG:
                if k in t.upper():
                    section = v
            expect = 1
            pending = []
            cur_item = None
            cur_group = None
            continue
        if re.search(r"^-*\s*PARTE\s+(II|2)\b", t.upper()):
            section = None
            pending = []
            cur_item = None
            cur_group = None
            continue
        if HEADER_FRAG.match(t) or (d["top"] > 798 and (re.search(r"\(cid:|CEBRASPE|CESPE|Subprograma|Caderno|–\s*\d+\s*–", t) or d["size"] < 9)) or (d["top"] < 40 and re.search(r"CEBRASPE|CESPE|\(cid:", t)):
            continue
        if NOISE.match(t) and (d["top"] < 45 or d["bottom"] > 800 or len(t) < 40):
            continue
        n = is_item_start(d, d["colL"])
        if n is not None and (d["font0"], round(d["size"], 1)) not in ITEM_FONTS:
            n = None
        if n is not None and FIX and expect is not None:
            n = expect  # 2017: algarismos do número do item não são confiáveis; vale a sequência
            if cur_group is not None and not cur_group["items"] and cur_item is None:
                gt = " ".join(x[1].get("text", "") for x in cur_group["parts"] + pending if x[0] == "line")
                refs = [int(v) for v in re.findall(r"\bite(?:m|ns)\s+(?:de\s+)?(\d{1,3})", gt)]
                if refs and abs(min(refs) - expect) <= 3:
                    n = min(refs)
        ok = n is not None and (
            n <= 160 and (expect is None or expect <= n <= expect + 3) or (n == 1 and section) or (n == 11 and expect in (None, 1, 11))
        )
        if ok:
            carry = []
            if pending:
                if cur_item is not None and (cur_item["op"] or all(k == "fig" for k, _, _ in pending)):
                    carry = pending  # figura entre um item e o próximo: vai com o próximo ("figura acima")
                    pending = []
                else:
                    flush_to_item()
            if cur_group is None:
                cur_group = new_group()
            body = re.sub(r"^(\d{1,3}|\(cid:\d+\))\s*", "", t)
            cur_item = {"n": n, "lang": section, "g": cur_group["id"], "parts": carry + [("line", dict(d, text=body), d["colR"])], "op": {}, "indent": None, "pi": d["pi"]}
            cur_opt = None
            items.append(cur_item)
            cur_group["items"].append(n)
            expect = n + 1
            continue
        letter = opt_letter(d) if cur_item else None
        if letter is None and cur_item is not None and re.fullmatch(r"[A-D]", t):
            nxt = "ABCD"[len(cur_item["op"])] if len(cur_item["op"]) < 4 else None
            if t == nxt:
                letter = t
        if letter and cur_item is not None:
            flush_to_item()
            moved = []
            tgt = item_target()
            # figura da alternativa desenhada um pouco acima da letra: vem para esta alternativa
            while tgt and tgt[-1][0] == "fig" and tgt[-1][1]["pi"] == d["pi"] and tgt[-1][1]["box"][3] >= d["top"] - 2 and tgt[-1][1]["box"][1] <= d["bottom"]:
                moved.insert(0, tgt.pop())
            cur_opt = letter
            cur_item["op"][letter] = [("line", dict(d, text=re.sub(r"^[A-E](\s+|$)", "", t)), d["colR"])] + moved
            tx = [c for c in d["chars"][1:] if c["text"].strip()]
            cur_item["opt_x"] = (tx[0]["x0"] - d["colL"]) if tx else 20
            continue
        if cur_item is not None:
            how = continues_item(d)
            if how:
                flush_to_item()
                if how == "item" and cur_item["indent"] is None:
                    cur_item["indent"] = d["x0"] - d["colL"]
                item_target().append(("line", d, d["colR"]))
                continue
            ind = d["x0"] - d["colL"]
            if ind > 26 or d.get("small"):
                pending.append(("line", d, d["colR"]))  # centralizada: decide pela próxima linha
                continue
        # texto-base
        if cur_item is not None or cur_group is None:
            start_group()
        else:
            cur_group["parts"].extend(pending)
            pending = []
        cur_group["parts"].append(("line", d, d["colR"]))
    else:  # figura
        if cur_item is not None:
            last = item_target()[-1][1]
            near = last["pi"] == d["pi"] and last["colL"] == d["colL"] and d["top"] - last.get("bottom", last.get("box", [0, 0, 0, 0])[3]) < 18
            if cur_opt is not None:
                ol = next((x[1] for x in reversed(cur_item["op"][cur_opt]) if x[0] == "line"), None)
                beside = ol is not None and ol["pi"] == d["pi"] and d["box"][1] <= ol["bottom"] + 4 and (not ol["text"].strip() or d["box"][3] >= ol["top"])
                near = near and (beside or (ol is not None and not ol["text"].strip()))
            if near and not pending and (d["x0"] - d["colL"] > 8 or d.get("formula")):
                item_target().append(("fig", d, None))
            else:
                pending.append(("fig", d, None))
            continue
        if cur_group is None:
            start_group()
        cur_group["parts"].append(("fig", d, None))
if pending:
    flush_to_item()

# ---------------------------------------------------------------- texto corrido
words = collections.Counter()
for kind, d in elements:
    if kind == "line":
        for w in re.findall(r"\w+(?:-\w+)*", d["text"].lower()):
            words[w] += 1


def join(prev, nxt):
    if prev.endswith("-") and nxt[:1].isalpha() and nxt[:1].islower():
        a = re.search(r"(\w+)-$", prev)
        b = re.match(r"(\w+)", nxt)
        if a and b and (a.group(1) + "-" + b.group(1)).lower() in words and (a.group(1) + b.group(1)).lower() not in words:
            return prev + nxt
        return prev[:-1] + nxt
    return prev + " " + nxt


def render_parts(parts, name):
    paras = []
    cur = None
    prev = None
    for kind, d, colR in parts:
        if kind == "fig":
            if cur:
                paras.append(cur)
                cur = None
            paras.append(save_crop(d["pi"], d["box"], name))
            prev = None
            continue
        t = d["text"]
        if d.get("cidimg"):
            if cur:
                paras.append(cur)
                cur = None
            paras.append(save_crop(d["pi"], d["cidimg"], name))
            prev = None
            continue
        if cur is None:
            cur = t
        else:
            gap = d["top"] - prev["bottom"]
            ended_short = prev["x1"] < (colR or prev["colR"]) - 18
            new_par = (
                d["pi"] != prev["pi"] and False
            ) or gap > max(6, prev["size"] * 0.75) or ended_short or (d["x0"] - d["colL"] > 22 and prev["x1"] > (colR or prev["colR"]) - 18 and re.search(r"[.!?:”\"»)]$", prev["text"]))
            if d["pi"] != prev["pi"] or d["colL"] != prev["colL"]:
                new_par = ended_short or bool(re.search(r"[.!?:]$", prev["text"])) and d["x0"] - d["colL"] > 22
            if new_par:
                paras.append(cur)
                cur = t
            else:
                cur = join(cur, t)
        prev = d
    if cur:
        paras.append(cur)
    return "\n".join(p.strip() for p in paras if p.strip())


out_groups = []
for g in groups:
    st = render_parts(g["parts"], f"t{g['id']:02d}") if g["parts"] else ""
    out_groups.append({"id": g["id"], "st": st, "items": g["items"]})
out_items = []
for it in items:
    key = f"{it['n']}{it['lang'] or ''}"
    st = render_parts(it["parts"], f"q{key}")
    op = {k: render_parts(v, f"q{key}{k}") for k, v in sorted(it["op"].items())}
    out_items.append({"n": it["n"], "lang": it["lang"], "g": it["g"], "st": st, "op": op})

json.dump({"groups": out_groups, "items": out_items}, open(os.path.join(OUT, f"{YEAR}.json"), "w"), ensure_ascii=False, indent=1)
seq = [f"{i['n']}{i['lang'] or ''}" for i in out_items]
print(YEAR, len(out_items), "itens;", len(out_groups), "textos;", "sequência:", " ".join(seq))
