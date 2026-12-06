"""
AFA (EA CFOAV/CFOINT/CFOINF), provas objetivas, versão A: recorta cada questão fiel ao original.

  Páginas em duas colunas; questão começa com "NN - " na margem da coluna.
  enunciado -> uma imagem (as partes em colunas/páginas diferentes empilhadas)
  a)–d)     -> uma imagem por alternativa (sem o "a)"), alinhadas pela esquerda
  textos    -> TEXTO I / TEXT / Directions / constantes da Física -> grupos (ctx)
  tx        -> texto do PDF, para a busca
  A redação (e tudo depois de "PROVA DE REDAÇÃO") fica de fora; colunas de RASCUNHO são ignoradas.

    python3 extract.py ANO     (ANO = ano do exame: 2018, 2019, 2021 … 2025)
Saída: /tmp/afa/out/ANO.json e /tmp/afa/out/img/ANO/*.png
"""
import glob, json, os, re, subprocess, sys
import numpy as np
import pdfplumber
from PIL import Image

Y = int(sys.argv[1])
PDF = f"/tmp/afa/pdf/{Y}.pdf"
OUT = "/tmp/afa/out"
IMG = f"{OUT}/img/{Y}"
PG = f"/tmp/afa/pages/{Y}"
os.makedirs(IMG, exist_ok=True)
os.makedirs(PG, exist_ok=True)
DPI = 200
S = DPI / 72
MM = 25.4 / DPI
TOP, BOT = 41.5, 813.5
OV = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "overrides.json"))).get(str(Y), {})

pdf = pdfplumber.open(PDF)
if not os.path.exists(f"{PG}/p-01.png"):
    subprocess.run(["pdftoppm", "-r", str(DPI), "-gray", "-png", PDF, f"{PG}/p"], check=True)
_pages = {}


def page_img(pi):
    if pi not in _pages:
        fs = sorted(glob.glob(f"{PG}/p-*.png"))
        _pages[pi] = np.array(Image.open(fs[pi]).convert("L"))
    return _pages[pi]


def columns(pi):
    p = pdf.pages[pi]
    div = [l for l in p.lines + p.rects if l["bottom"] - l["top"] > 300 and l["x1"] - l["x0"] < 4 and 280 < l["x0"] < 315]
    if div:
        x = (div[0]["x0"] + div[0]["x1"]) / 2
        return [(24.5, x - 0.8), (x + 0.8, 570.5)]
    return [(24.5, 570.5)]


# ------------------------------------------------------------------ linhas de texto por coluna
_lines = {}


def lines(pi, ci):
    key = (pi, ci)
    if key in _lines:
        return _lines[key]
    x0, x1 = columns(pi)[ci]
    chs = [c for c in pdf.pages[pi].chars if x0 - 1 <= c["x0"] and c["x1"] <= x1 + 1 and TOP < c["top"] < BOT and c["text"].strip()]
    chs.sort(key=lambda c: (c["top"], c["x0"]))
    rows = []
    for c in chs:
        mid = (c["top"] + c["bottom"]) / 2
        for r in rows:
            if abs(r["mid"] - mid) < 2.6 and (c["size"] > 6 or True):
                r["chars"].append(c)
                break
        else:
            rows.append({"mid": mid, "chars": [c]})
    # índices/expoentes isolados numa "linha" própria: junta à linha normal mais próxima
    big = [r for r in rows if any(c["size"] > 7.5 for c in r["chars"])]
    keep = []
    for r in rows:
        if r in big or not big:
            keep.append(r)
            continue
        nb = min(big, key=lambda b: abs(b["mid"] - r["mid"]))
        if abs(nb["mid"] - r["mid"]) <= 6:
            nb["chars"] += r["chars"]
        else:
            keep.append(r)
    rows = keep
    out = []
    for r in rows:
        cs = sorted(r["chars"], key=lambda c: c["x0"])
        txt, prev = "", None
        for c in cs:
            if prev is not None and c["x0"] - prev["x1"] > 1.6:
                txt += " "
            txt += c["text"]
            prev = c
        big = [c for c in cs if c["size"] > 7] or cs
        out.append({"top": min(c["top"] for c in big), "bottom": max(c["bottom"] for c in big), "x0": cs[0]["x0"],
                    "x1": cs[-1]["x1"], "text": txt, "chars": cs, "pi": pi, "ci": ci})
    out.sort(key=lambda l: l["top"])
    # linhas de índice/expoente coladas: junta as muito próximas sem sobreposição horizontal? mantém simples
    _lines[key] = out
    return out


QSTART = re.compile(r"^(\d)\s?(\d)\s?[-–]\s")
TITLE = re.compile(r"^(TEXTO|TEXT)(\s+[IVX]+)?$")
INSTR = re.compile(r"^(Directions?\s*:|Leia (o|os) texto|Read (the )?text|Instruç)", re.I)
SUBJ = re.compile(r"^(LÍNGUA PORTUGUESA|LÍNGUA INGLESA|MATEMÁTICA|FÍSICA)$")

# ------------------------------------------------------------------ fluxo de leitura
flow = []  # segmentos (pi, ci, y0, y1)
stop = False
for pi in range(len(pdf.pages)):
    t = pdf.pages[pi].extract_text() or ""
    if "CADERNO DE QUESTÕES" in t or "Orientações aos candidatos" in t:
        continue
    yr = None
    if "PROVA DE REDAÇÃO" in t:
        hit = pdf.pages[pi].search("PROVA DE REDAÇÃO")
        yr = hit[0]["top"] if hit else TOP
        stop = True
    if len(columns(pi)) < 2:
        if stop:
            break
        continue
    for ci, (x0, x1) in enumerate(columns(pi)):
        ls = lines(pi, ci)
        y1 = BOT
        for l in ls:
            if l["text"].replace(" ", "") == "RASCUNHO":
                y1 = l["top"] - 2
                break
        if yr is not None:
            y1 = min(y1, yr - 2)
        ls = [l for l in ls if l["bottom"] <= y1 + 1]
        if not ls:
            continue
        flow.append((pi, ci, TOP, y1))
    if stop:
        break

# âncoras: (seg, y, kind, info)
anchors = []
for si, (pi, ci, y0, y1) in enumerate(flow):
    x0, _ = columns(pi)[ci]
    for l in lines(pi, ci):
        if not (y0 <= l["top"] < y1):
            continue
        tx = l["text"].strip()
        m = QSTART.match(tx)
        if m and l["x0"] < x0 + 12:
            anchors.append([si, l["top"], "q", int(m.group(1) + m.group(2)), l])
        elif SUBJ.match(tx):
            anchors.append([si, l["top"], "subj", tx, l])
        elif TITLE.match(tx):
            anchors.append([si, l["top"], "title", tx, l])
        elif re.match(r"^Consider(e)? (o )?(Text|texto)", tx) and l["x0"] < x0 + 12:
            anchors.append([si, l["top"], "pre", tx, l])
        elif INSTR.match(tx) and l["x0"] < x0 + 20:
            anchors.append([si, l["top"], "instr", tx, l])
        elif re.match(r"^Nas questões de Física", tx):
            anchors.append([si, l["top"], "instr", tx, l])

for n, (pi, top) in OV.get("qstart", {}).items():
    pass

qs = [a[3] for a in anchors if a[2] == "q"]
assert qs == list(range(1, 65)), (Y, qs)

# junta instrução + título seguidos (sem questão entre eles) num só grupo
merged = []
for a in anchors:
    if a[2] == "title" and merged and merged[-1][2] == "instr" and merged[-1][5] is None:
        merged[-1][5] = a[3]
        continue
    merged.append(a + [a[3] if a[2] == "title" else None])
anchors = merged


def segs_between(a, b):
    """partes do fluxo entre a âncora a (inclusive) e b (exclusive)"""
    out = []
    pad = lambda x: 3.5 if x[2] == "q" else 1.5
    sa, ya = a[0], a[1] - (pad(a) if len(a) > 2 else 1.5)
    sb, yb = (b[0], b[1] - pad(b)) if b else (len(flow) - 1, flow[-1][3])
    for si in range(sa, sb + 1):
        pi, ci, y0, y1 = flow[si]
        lo = max(ya, y0) if si == sa else y0
        hi = yb if si == sb else y1
        if hi - lo > 2:
            out.append((pi, ci, lo, hi))
    return out


def col_img(pi, ci, y0, y1, xa=None, xb=None):
    x0, x1 = columns(pi)[ci]
    xa = x0 + 1 if xa is None else xa
    xb = x1 - 1 if xb is None else xb
    a = page_img(pi)[int(y0 * S):int(y1 * S), int(xa * S):int(xb * S)].copy()
    return a


def tight(a, pad=8):
    if a is None or not a.size:
        return None
    m = a < 200
    if not m.any():
        return None
    rr = np.where(m.any(axis=1))[0]
    cc = np.where(m.any(axis=0))[0]
    return a[max(0, rr[0] - pad):rr[-1] + pad + 1, max(0, cc[0] - pad):cc[-1] + pad + 1]


def stack(parts, gap=14, left=None):
    parts = [p for p in parts if p is not None]
    if not parts:
        return None
    w = max(p.shape[1] for p in parts)
    h = sum(p.shape[0] for p in parts) + gap * (len(parts) - 1)
    c = np.full((h, w), 255, np.uint8)
    y = 0
    for p in parts:
        c[y:y + p.shape[0], :p.shape[1]] = p
        y += p.shape[0] + gap
    return c


def save(a, name):
    if a is None:
        return ""
    Image.fromarray(a).save(f"{IMG}/{name}.png", optimize=True)
    return f"[[img:/banco/afa/{Y}/{name}.png|{a.shape[1] * MM:.1f}]]"


def seg_text(parts, xcut=None):
    out = []
    for pi, ci, y0, y1 in parts:
        for l in lines(pi, ci):
            if y0 <= (l["top"] + l["bottom"]) / 2 <= y1:
                out.append(l["text"])
    return " ".join(out)


def blank_rows(pi, ci, xa=None, xb=None):
    x0, x1 = columns(pi)[ci]
    xa = x0 + 1 if xa is None else xa
    xb = x1 - 1 if xb is None else xb
    a = page_img(pi)[:, int(xa * S):int(xb * S)]
    return ~(a < 170).any(axis=1)


def best_cut(pi, ci, ya, yb):
    """centro da maior faixa em branco entre ya e yb (pt); se não houver, yb"""
    b = blank_rows(pi, ci)
    i0, i1 = int(ya * S), int(yb * S)
    best, bs, run, rs = 0, None, 0, None
    for y in range(i0, i1):
        if b[y]:
            if run == 0:
                rs = y
            run += 1
            if run > best:
                best, bs = run, rs
        else:
            run = 0
    if bs is None or best < 2:
        return yb
    return (bs + best / 2) / S


def cut_above(pi, ci, ytop, ylim, minrun=1.6):
    """sobe a partir do topo da linha do marcador: atravessa a tinta que avança acima dela
    (frações, expoentes) e corta no meio da primeira faixa em branco de pelo menos minrun pt"""
    b = blank_rows(pi, ci)
    y = int(ytop * S) - 1
    lim = int(max(ylim, ytop - 30) * S)
    while y > lim:
        while y > lim and not b[y]:
            y -= 1
        e = y
        while y > lim and b[y]:
            y -= 1
        if e - y >= minrun * S or y <= lim:
            return (y + 1 + e) / 2 / S
    return ytop - 0.5


def row_cut(pi, ci, mline, mx1, ylim):
    """corte acima da linha do marcador: sobe pelas linhas do PDF pulando as que pertencem à própria
    alternativa (numeradores, expoentes: começam à direita do marcador e estão a menos de uma linha)
    e corta na faixa em branco entre a linha anterior e a alternativa"""
    mid = lambda l: (l["top"] + l["bottom"]) / 2
    cur = mline
    above = sorted([l for l in lines(pi, ci) if mid(l) < mid(mline) - 1 and l["bottom"] > ylim], key=mid, reverse=True)
    L = None
    # marcador sem conteúdo logo à direita na própria linha: a alternativa é uma fração empilhada
    stacked = not any(mx1 < c["x0"] < mx1 + 14 for c in mline["chars"])
    lim7 = 9.5 if stacked else 7.0
    for l in above:
        dm = mid(cur) - mid(l)
        if (dm < lim7 and l["x0"] >= mx1 - 0.5) or (dm < 11.5 and l["x0"] >= mx1 + 14):
            cur = l
            continue
        L = l
        break
    if L is None:
        return cut_above(pi, ci, cur["top"], ylim)
    x0, x1 = columns(pi)[ci]
    i0, i1 = int(mid(L) * S), int(max(mid(cur), mid(mline) - 1.5) * S)
    if i1 <= i0 + 1:
        return (L["bottom"] + cur["top"]) / 2
    cnt = (page_img(pi)[i0:i1, int((x0 + 1) * S):int((x1 - 1) * S)] < 170).sum(axis=1)
    m = cnt.min()
    target = ((L["bottom"] + cur["top"]) / 2) * S - i0
    runs, st = [], None
    for i, v in enumerate(list(cnt) + [10 ** 9]):
        if v <= m and st is None:
            st = i
        elif v > m and st is not None:
            runs.append((st, i))
            st = None
    best = max(runs, key=lambda r: (r[1] - r[0], -abs((r[0] + r[1]) / 2 - target)))
    return (i0 + (best[0] + best[1]) / 2) / S


def option_markers(parts):
    """marcadores a) b) c) d) (os últimos a–d em ordem) dentro das partes"""
    cands = []
    for k, (pi, ci, y0, y1) in enumerate(parts):
        x0, x1 = columns(pi)[ci]
        for l in lines(pi, ci):
            if not (y0 <= l["top"] < y1):
                continue
            cs = l["chars"]
            for i, c in enumerate(cs[:-1]):
                if c["text"] in "abcd" and cs[i + 1]["text"] == ")" and cs[i + 1]["x0"] - c["x1"] < 2:
                    if i > 0 and c["x0"] - cs[i - 1]["x1"] < 3:
                        continue
                    if i + 2 < len(cs) and cs[i + 2]["x0"] - cs[i + 1]["x1"] < 0.8:
                        continue
                    cands.append({"L": c["text"], "k": k, "pi": pi, "ci": ci, "top": l["top"], "ctop": c["top"],
                                  "x0": c["x0"], "x1": cs[i + 1]["x1"], "line": l})
    # última sequência a,b,c,d
    order = sorted(cands, key=lambda m: (m["k"], round(m["top"]), m["x0"]))
    ia = [i for i, m in enumerate(order) if m["L"] == "a"]
    for i in reversed(ia):
        got = {"a": order[i]}
        for m in order[i + 1:]:
            if m["L"] not in got and m["L"] in "bcd":
                got[m["L"]] = m
        if len(got) == 4:
            return got
    return None


def end_below(pi, ci, ystart, yend, gap=12):
    """primeira faixa em branco de pelo menos `gap` pt abaixo de ystart; senão yend"""
    b = blank_rows(pi, ci)
    y, e = int(ystart * S), int(yend * S)
    run = 0
    while y < e:
        if b[y]:
            run += 1
            if run >= gap * S:
                return (y - run + 3) / S
        else:
            run = 0
        y += 1
    return yend


questions, groups = [], []
pre = None
cur_group = None
gcount = 0
qa = [i for i, a in enumerate(anchors)]
for idx, a in enumerate(anchors):
    b = anchors[idx + 1] if idx + 1 < len(anchors) else None
    parts = segs_between(a, b)
    kind = a[2]
    if kind == "subj":
        # o que vem logo depois do cabeçalho da disciplina e antes da próxima âncora vira grupo (constantes)
        l = a[4]
        parts = segs_between([a[0], l["bottom"] + 2], b)
        txt = seg_text(parts).strip()
        cur_group = None
        if len(txt) > 30:
            kind = "instr"
            a = [a[0], l["bottom"] + 2, "instr", txt[:40], None, None]
        else:
            continue
    if kind == "pre":
        pre = (parts, a[3])
        continue
    if kind in ("title", "instr"):
        gcount += 1
        gid = f"afa-{Y}-t{gcount:02d}"
        im = stack([tight(col_img(pi, ci, y0, y1)) for pi, ci, y0, y1 in parts])
        title = a[5] if len(a) > 5 else None
        groups.append({"id": gid, "st": save(im, f"t{gcount:02d}"), "title": title, "tx": seg_text(parts)})
        cur_group = gid
        continue
    # questão
    n = a[3]
    ov = OV.get(str(n), {})
    if "grid" in ov or "vopts" in ov:
        if "grid" in ov:
            gx0, gy0, gx1, gy1 = ov["grid"]
        else:
            gx0, gy0, gx1 = ov["vopts"][0], ov["vopts"][1], 568
        k = next(i for i, p in enumerate(parts) if p[2] <= gy0 <= p[3] and columns(p[0])[p[1]][0] - 2 <= gx0 <= columns(p[0])[p[1]][1])
        pi, ci = parts[k][0], parts[k][1]
        gx1 = min(gx1, columns(pi)[ci][1] - 1)
        st_parts = parts[:k] + [(pi, ci, parts[k][2], gy0 - 2)]
        l0 = a[4]
        imgs = []
        for j, (p2, c2, ya, yb) in enumerate(st_parts):
            im = col_img(p2, c2, ya, yb)
            if j == 0:
                x0, _ = columns(p2)[c2]
                cs = l0["chars"]
                dash = next(i for i, c in enumerate(cs) if c["text"] in "-–")
                xe = cs[dash]["x1"] + 0.8
                im[max(0, int((l0["top"] - 1 - ya) * S)):int((l0["bottom"] + 1 - ya) * S), :max(0, int((xe - x0 - 1) * S))] = 255
            imgs.append(tight(im))
        if "grid" in ov:
            G = page_img(pi)[int(gy0 * S):int(gy1 * S), int(gx0 * S):int(gx1 * S)] < 170

            def mid_gap(v):
                L = len(v)
                best, bs, run, rs = 0, L // 2, 0, 0
                for i in range(L // 4, 3 * L // 4):
                    if not v[i]:
                        if run == 0:
                            rs = i
                        run += 1
                        if run > best:
                            best, bs = run, rs + run // 2
                    else:
                        run = 0
                return bs
            xm = gx0 + mid_gap(G.any(axis=0)) / S
            ym = gy0 + mid_gap(G.any(axis=1)) / S
            quad = {"a": (gx0, gy0, xm, ym), "c": (xm, gy0, gx1, ym), "b": (gx0, ym, xm, gy1), "d": (xm, ym, gx1, gy1)}
        else:
            ys = ov["vopts"][1:]
            quad = {L: (gx0, ys[i], gx1, ys[i + 1]) for i, L in enumerate("abcd")}
        ops = {}
        for L, (qx0, qy0, qx1, qy1) in quad.items():
            im = page_img(pi)[int(qy0 * S):int(qy1 * S), int(qx0 * S):int(qx1 * S)].copy()
            im = tight(im)
            # apaga o rótulo "a)" do canto superior esquerdo
            ink = im < 170
            cols = ink.any(axis=0)
            c = np.where(cols)[0][0]
            while c < len(cols) and (cols[c] or cols[c:c + 9].any()):
                c += 1
            im[:, :c + 1] = 255
            ops[L] = tight(im)
        questions.append({"n": n, "st": save(stack(imgs), f"q{n:02d}"), "op": [save(ops[L], f"q{n:02d}-{L.upper()}") for L in "abcd"],
                          "ctx": cur_group, "refs": [], "tx": re.sub(r"^\d\s?\d\s?[-–]\s*", "", seg_text(parts)), "tail": False})
        continue
    mk = option_markers(parts)
    if not mk:
        pi = parts[0][0]
        print("SEM MARCADORES", Y, n, [(p[0] + 1, p[1], round(p[2]), round(p[3])) for p in parts],
              [(round(im["x0"]), round(im["top"]), round(im["x1"]), round(im["bottom"])) for p in {q[0] for q in parts} for im in pdf.pages[p].images])
        continue
    ma = mk["a"]
    # fim do enunciado: maior faixa branca logo acima de a)
    ka = ma["k"]
    pi, ci, y0, y1 = parts[ka]
    st_end = row_cut(pi, ci, ma["line"], ma["x1"], y0)
    st_parts = parts[:ka] + ([(pi, ci, y0, st_end)] if st_end - y0 > 3 else [])
    # tira o "NN -" do início
    l0 = a[4]
    imgs = []
    for j, (p2, c2, ya, yb) in enumerate(st_parts):
        im = col_img(p2, c2, ya, yb)
        if j == 0:
            x0, _ = columns(p2)[c2]
            cs = l0["chars"]
            dash = next(i for i, c in enumerate(cs) if c["text"] in "-–")
            xe = cs[dash]["x1"] + 0.8
            im[max(0, int((l0["top"] - 1 - ya) * S)):int((l0["bottom"] + 1 - ya) * S), :max(0, int((xe - x0 - 1) * S))] = 255
        imgs.append(tight(im))
    if pre:
        imgs = [tight(col_img(*p)) for p in pre[0]] + imgs
    st_img = stack(imgs)
    # alternativas: agrupa por linha
    ms = [mk[L] for L in "abcd"]
    rows = []
    for m in ms:
        for r in rows:
            if r[0]["k"] == m["k"] and abs(r[0]["top"] - m["top"]) < 3:
                r.append(m)
                break
        else:
            rows.append([m])
    for r in rows:
        r.sort(key=lambda m: m["x0"])
    bounds = []  # (k, ytop, ybot) por linha
    for ri, r in enumerate(rows):
        k = r[0]["k"]
        pi, ci, y0, y1 = parts[k]
        ytop = st_end if ri == 0 else None
        if ri > 0:
            pr = rows[ri - 1]
            if pr[0]["k"] == k:
                ytop = row_cut(pi, ci, r[0]["line"], r[0]["x1"], pr[0]["line"]["top"])
            else:
                ytop = max(y0, r[0]["top"] - 3)
        if ri == 0 and r[0]["k"] != ka:
            ytop = r[0]["top"] - 3
        bounds.append([k, ytop, None])
    for ri in range(len(rows)):
        k = bounds[ri][0]
        if ri + 1 < len(rows) and bounds[ri + 1][0] == k:
            bounds[ri][2] = bounds[ri + 1][1]
        else:
            bounds[ri][2] = end_below(parts[k][0], parts[k][1], max(m["line"]["bottom"] for m in rows[ri]), parts[k][3])
    ops = {}
    tail = []
    for ri, r in enumerate(rows):
        k, ytop, ybot = bounds[ri]
        pi, ci, y0, y1 = parts[k]
        x0c, x1c = columns(pi)[ci]
        for j, m in enumerate(r):
            xa = max(x0c + 1, m["x0"] - 1.2)
            xb = r[j + 1]["x0"] - 1.5 if j + 1 < len(r) else x1c - 1
            im = col_img(pi, ci, ytop, ybot, xa, xb)
            # apaga o "a)" (o conteúdo à esquerda do marcador, como rótulos de eixos, fica)
            cs = [c for c in m["line"]["chars"] if m["x0"] - 0.1 <= c["x0"] and c["x1"] <= m["x1"] + 0.1]
            mt = min(c["top"] for c in cs) - 0.8
            mb = max(c["bottom"] for c in cs) + 0.8
            im[max(0, int((mt - ytop) * S)):max(0, int((mb - ytop) * S)), :max(0, int((m["x1"] + 0.7 - xa) * S))] = 255
            # continuação da última alternativa na coluna seguinte (antes da próxima âncora)
            if ri == len(rows) - 1 and j == len(r) - 1 and k + 1 < len(parts):
                extra = [tight(col_img(*parts[kk])) for kk in range(k + 1, len(parts)) if len(seg_text([parts[kk]]).strip()) >= 3]
                extra = [e for e in extra if e is not None]
                if extra:
                    tail.append(n)
                    im = stack([tight(im)] + extra, gap=4)
            ops[m["L"]] = tight(im)
    st = save(st_img, f"q{n:02d}")
    op = [save(ops[L], f"q{n:02d}-{L.upper()}") for L in "abcd"]
    tx = seg_text(parts)
    tx = re.sub(r"^\d\s?\d\s?[-–]\s*", "", tx)
    if pre:
        tx = pre[1] + " " + tx
        pre = None
    # texto citado na questão (texto II, Text III …)
    refs = re.findall(r"\b(?:texto|text)s?\s+([IVX]+)\b", tx, re.I)
    questions.append({"n": n, "st": st, "op": op, "ctx": cur_group, "refs": refs, "tx": tx, "tail": n in tail})

json.dump({"questions": questions, "groups": groups}, open(f"{OUT}/{Y}.json", "w"), ensure_ascii=False, indent=1)
print(Y, len(questions), "questões;", len(groups), "grupos; continuação:", tail and [q["n"] for q in questions if q["tail"]])
