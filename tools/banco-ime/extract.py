"""
IME 1ª fase (prova objetiva): recorta cada questão fiel ao original.

  Cada questão vem numa caixa com a barra "Nª QUESTÃO   Valor: 0,25".
  enunciado -> uma imagem (abaixo da barra até a primeira linha de alternativas)
  A–E       -> uma imagem por alternativa (sem o "(A)")
  tx        -> texto do PDF, para a busca

    python3 extract.py ANO          (ANO = 2019 … 2026, vestibular ANO-1/ANO)
Saída: /tmp/ime/out/ANO.json e /tmp/ime/out/img/ANO/*.png
"""
import glob, json, os, re, subprocess, sys
import numpy as np
import pdfplumber
from PIL import Image

PROVA = {2019: "622c0a2f", 2020: "f375b444", 2021: "5b2d49a2", 2022: "1ea89104",
         2023: "84eaaef3", 2024: "341253ae", 2025: "06a782e4", 2026: "ca49abfe"}
Y = int(sys.argv[1])
PDF = glob.glob(f"/mnt/user-data/uploads/{PROVA[Y]}-*")[0]
OUT = "/tmp/ime/out"
IMG = f"{OUT}/img/{Y}"
PG = f"/tmp/ime/pages/{Y}"
os.makedirs(IMG, exist_ok=True)
os.makedirs(PG, exist_ok=True)
DPI = 200
S = DPI / 72  # pt -> px
MM = 25.4 / DPI

pdf = pdfplumber.open(PDF)
if not os.path.exists(f"{PG}/p-01.png"):
    subprocess.run(["pdftoppm", "-r", str(DPI), "-gray", "-png", PDF, f"{PG}/p"], check=True)
_pages = {}


def page_img(pi):
    if pi not in _pages:
        fs = sorted(glob.glob(f"{PG}/p-*.png"))
        _pages[pi] = np.array(Image.open(fs[pi]).convert("L"))
    return _pages[pi]


def words(pi):
    return pdf.pages[pi].extract_words(keep_blank_chars=False, use_text_flow=False, extra_attrs=["size"])


HDR = re.compile(r"^(\d{1,2})ª$")


def headers(pi):
    ws = words(pi)
    out = []
    for i, w in enumerate(ws):
        m = HDR.match(w["text"])
        if m and i + 1 < len(ws) and ws[i + 1]["text"].upper().startswith("QUEST") and abs(ws[i + 1]["top"] - w["top"]) < 4:
            out.append((int(m.group(1)), w["top"], w["bottom"]))
    return out


def hlines(pi):
    """linhas horizontais (bordas da caixa e das barras) em pt"""
    p = pdf.pages[pi]
    ys = []
    for r in p.rects + p.lines:
        if r["x1"] - r["x0"] > 300:
            if r["bottom"] - r["top"] < 4:
                ys.append((r["top"] + r["bottom"]) / 2)
            else:
                ys += [r["top"], r["bottom"]]
    return sorted(ys)


def box_x(pi):
    p = pdf.pages[pi]
    big = [r for r in p.rects + p.lines if r["x1"] - r["x0"] > 300]
    if not big:
        return 28, 567
    return min(r["x0"] for r in big), max(r["x1"] for r in big)


def body_end(pi):
    ys = hlines(pi)
    return ys[-1] if ys else pdf.pages[pi].height - 40


# ------------------------------------------------------------------ regiões de cada questão
regions = {}  # n -> list of (pi, y0, y1)  (pt)
order = []
last = None
for pi in range(len(pdf.pages)):
    hs = headers(pi)
    t = pdf.pages[pi].extract_text() or ""
    if not hs:
        if last is not None and "RASCUNHO" not in t and re.search(r"\(A\)|\(E\)", t):
            # continuação sem cabeçalho
            ys = hlines(pi)
            regions[last].append((pi, ys[0] if ys else 30, body_end(pi)))
        continue
    ys = hlines(pi)
    # conteúdo antes do primeiro cabeçalho = continuação da anterior (se não for a abertura da matéria)
    first_top = hs[0][1]
    above = [y for y in ys if y < first_top - 1]
    if last is not None and above and "QUEST" not in t[: t.find("ª")].upper() and not re.search(r"QUEST\S* DE \d", t[:300], re.I):
        top = above[0]
        bar_top = above[-1]
        txt = [w for w in words(pi) if top + 2 < w["top"] < bar_top - 2]
        if txt:
            regions[last].append((pi, top, bar_top))
    for k, (n, ht, hb) in enumerate(hs):
        below = [y for y in ys if hb < y < hb + 25]
        y0 = below[0] if below else hb + 6
        if k + 1 < len(hs):
            nxt = hs[k + 1][1]
            y1 = max([y for y in ys if y0 + 5 < y < nxt - 1], default=nxt - 5)
        else:
            y1 = body_end(pi)
        regions[n] = [(pi, y0, y1)]
        order.append(n)
        last = n

assert sorted(regions) == list(range(1, 41)), (Y, sorted(regions))


# ------------------------------------------------------------------ recortes
def ink_rows(a):
    return (a < 170).any(axis=1)


def crop(pi, y0, y1, x0=None, x1=None):
    bx0, bx1 = box_x(pi)
    a = page_img(pi)[int(y0 * S) + 4:int(y1 * S) - 3, int((bx0 + 2.5) * S):int((bx1 - 2.5) * S)].copy()
    # tira restos das bordas da caixa (linhas que cruzam quase toda a largura da caixa)
    if a.size:
        a[(a < 140).mean(axis=1) > 0.85] = 255
        colfull = (a < 140).mean(axis=0) > 0.9
        colfull[12:-12] = False  # só as bordas laterais da caixa (não os traços de colchetes, chaves etc.)
        a[:, colfull] = 255
    off = int((bx0 + 2.5) * S)
    xa = 0 if x0 is None else max(0, int(x0 * S) - off)
    xb = a.shape[1] if x1 is None else max(xa + 1, int(x1 * S) - off)
    return a[:, xa:xb]


def tight(a, pad=8):
    m = a < 215
    if not m.any():
        return None
    rr = np.where(m.any(axis=1))[0]
    cc = np.where(m.any(axis=0))[0]
    a = a[max(0, rr[0] - pad):rr[-1] + pad + 1, max(0, cc[0] - pad):cc[-1] + pad + 1]
    return a


def stack(parts, gap=14):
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
    return f"[[img:/banco/ime/{Y}/{name}.png|{a.shape[1] * MM:.1f}]]"


MARK = re.compile(r"^\(?([A-Ea-e])\)$")


def markers(pi, y0, y1):
    cands = []
    for w in words(pi):
        m = MARK.match(w["text"])
        if m and y0 < w["top"] < y1:
            cands.append((m.group(1).upper(), w["text"].startswith("("), w))
    cands.sort(key=lambda c: (round(c[2]["top"] / 6), c[2]["x0"]))
    for paren in (True, False):
        cs = [c for c in cands if c[1] == paren]
        if {c[0] for c in cs} >= set("ABCDE"):
            ia = max(i for i, c in enumerate(cs) if c[0] == "A")
            out = {"A": cs[ia][2]}
            for L, _, w in cs[ia + 1:]:
                if L not in out:
                    out[L] = w
            if len(out) == 5:
                return out
    return {c[0]: c[2] for c in cands}


def gap_center(pi, ya, yb):
    """centro da maior faixa em branco entre ya e yb (pt)"""
    a = page_img(pi)
    bx0, bx1 = box_x(pi)
    r = ink_rows(a[:, int((bx0 + 3) * S):int((bx1 - 3) * S)])
    i0, i1 = int(ya * S), int(yb * S)
    best, bs, run, rs = 0, None, 0, None
    for y in range(i0, i1):
        if not r[y]:
            if run == 0:
                rs = y
            run += 1
            if run > best:
                best, bs = run, rs
        else:
            run = 0
    if bs is None:
        return yb
    return (bs + best / 2) / S


def scan_up(pi, ytop, ylim, T=2.6):
    """sobe de ytop até a primeira faixa em branco de pelo menos T pt; devolve o centro dela"""
    a = page_img(pi)
    bx0, bx1 = box_x(pi)
    r = ink_rows(a[:, int((bx0 + 3) * S):int((bx1 - 3) * S)])
    y, stop = int(ytop * S), int(max(ylim, ytop - 13) * S)
    run = 0
    while y > stop:
        y -= 1
        if not r[y]:
            run += 1
        else:
            if run >= T * S:
                return (y + 1 + run / 2) / S
            run = 0
    if run >= T * S:
        return (stop + run / 2) / S
    # linhas coladas (expoentes encostando na linha de cima): corta na linha com menos tinta logo acima
    col = a[:, int((bx0 + 3) * S):int((bx1 - 3) * S)] < 170
    lo, hi = int(ylim * S) + 1, int((ytop - 0.5) * S)
    if hi <= lo:
        return ytop - 1
    cnt = col[lo:hi].sum(axis=1)
    m = cnt.min()
    idx = np.where(cnt <= m + 2)[0]
    return (lo + int(idx[-1])) / S


def choose_cut(pi, ya, yb, mx1, T=2.6):
    """corte entre ya e yb (topo do marcador): a maior faixa em branco, desde que entre ela e o
    marcador não haja linha de texto encostada à esquerda (linha quebrada da alternativa anterior)"""
    a = page_img(pi)
    bx0, bx1 = box_x(pi)
    r = ink_rows(a[:, int((bx0 + 3) * S):int((bx1 - 3) * S)])
    i0, i1 = int(ya * S), int(yb * S)
    runs, st = [], None
    for y in range(i0, i1 + 1):
        blank = y < i1 and not r[y]
        if blank and st is None:
            st = y
        elif not blank and st is not None:
            if y - st >= T * S:
                runs.append((st, y))
            st = None
    ws = words(pi)
    ok = []
    for s0, s1 in runs:
        c = (s0 + s1) / 2 / S
        # linha de texto (com palavras) inteira entre a faixa e o marcador, começando na margem
        ln = [w for w in ws if w["top"] > c and w["bottom"] < yb - 2 and w["x0"] < 520]
        rows_ = {}
        for w in ln:
            k = next((k for k in rows_ if abs(k - w["top"]) < 3), w["top"])
            rows_.setdefault(k, []).append(w)
        if any(min(w["x0"] for w in r) <= mx1 + 15 and sum(1 for w in r if "(cid" not in w["text"] and re.search(r"[A-Za-zÀ-ú]{3}", w["text"])) >= 1
               for r in rows_.values()):
            continue
        ok.append((s1 - s0, s1, c))
    if not ok:
        return scan_up(pi, yb, ya, T)
    best = max(o[0] for o in ok)
    good = [o for o in ok if o[0] >= 0.8 * best]
    return max(good, key=lambda o: o[1])[2]


def blank_above(pi, y, need):
    a = page_img(pi)
    bx0, bx1 = box_x(pi)
    r = ink_rows(a[:, int((bx0 + 3) * S):int((bx1 - 3) * S)])
    i = int(y * S) - 2
    k = 0
    while i > 0 and not r[i]:
        k += 1
        i -= 1
    return k >= need * S


def text_of(pi, y0, y1, x0=0, x1=9999):
    ws = [w for w in words(pi) if y0 <= w["top"] and w["bottom"] <= y1 + 1 and x0 <= w["x0"] and w["x1"] <= x1 + 1]
    ws.sort(key=lambda w: (round(w["top"] / 3), w["x0"]))
    return " ".join(w["text"] for w in ws)


# alternativas desenhadas dentro de uma figura (sem texto): caixas à mão (página, x0, y0, x1, y1 em pt)
OV = {
    (2023, 37): {"st_end": 104, "op": [(19, 62, 106, 154, 196), (19, 62, 233, 210, 323), (19, 329, 106, 448, 194),
                                       (19, 329, 202, 505, 282), (19, 330, 302, 450, 320)]},
    (2025, 22): {"st_end": 650, "op": [(10, 47, 652, 200, 712), (10, 215, 652, 352, 712), (10, 365, 652, 480, 712),
                                       (10, 47, 721, 200, 783), (10, 215, 721, 352, 783)]},
    (2021, 30): {"st_end": 414, "op": [(14, 72, 416, 210, 492), (14, 246, 416, 383, 492), (14, 415, 416, 556, 492),
                                       (14, 72, 494, 210, 571), (14, 246, 494, 383, 571)]},
}

# cortes entre as linhas de alternativas, quando as linhas se encostam (pt)
CUTS = {(2025, 40): [633.5, 649, 683, 716.3, 750.5]}

questions = []
problems = []
for n in sorted(regions):
    if (Y, n) in OV:
        ov = OV[(Y, n)]
        pi, y0, y1 = regions[n][0]
        st = save(tight(crop(pi, y0, ov["st_end"])), f"q{n:02d}")
        op = []
        for L, (opi, x0, oy0, x1, oy1) in zip("ABCDE", ov["op"]):
            op.append(save(tight(crop(opi, oy0, oy1, x0, x1), 6), f"q{n:02d}-{L}"))
        questions.append({"n": n, "st": st, "op": op, "tx": re.sub(r"\s+", " ", text_of(pi, y0, ov["st_end"]))})
        continue
    segs = regions[n]
    # acha a página/segmento com as alternativas (última ocorrência de (A))
    mk, mseg = None, None
    for si, (pi, y0, y1) in enumerate(segs):
        m = markers(pi, y0, y1)
        if "A" in m:
            mk, mseg = m, si
    if mk is None or len(mk) < 5:
        problems.append((n, "marcadores", sorted(mk or {})))
        mk = mk or {}
    st_parts, tx = [], []
    for si, (pi, y0, y1) in enumerate(segs):
        if si == mseg:
            # linhas de alternativas
            rows = {}
            for L, w in sorted(mk.items()):
                key = next((k for k in rows if abs(k - w["top"]) < 11), None)
                rows.setdefault(key if key is not None else w["top"], []).append((L, w))
            rtops = sorted(rows)
            mtop = {t: min(w["top"] for _, w in rows[t]) for t in rtops}
            mbot = {t: max(w["bottom"] for _, w in rows[t]) for t in rtops}
            mx1 = min(w["x1"] for _, w in rows[rtops[0]]) if rtops else 0
            starts = []
            if (Y, n) in CUTS:
                starts = list(CUTS[(Y, n)])
            for ri, t in enumerate(rtops):
                if (Y, n) in CUTS:
                    break
                if ri == 0:
                    # última linha do enunciado: começa à esquerda do "(A)"
                    above = [w["bottom"] for w in words(pi) if y0 < w["top"] and w["bottom"] < mtop[t] - 0.5 and w["x0"] < mx1 - 1]
                    lim = max(above, default=y0)
                    # figura acima das alternativas: o corte fica abaixo dela
                    lim = max([lim] + [im["bottom"] for im in pdf.pages[pi].images if lim < im["bottom"] < mtop[t] - 1])
                    starts.append(choose_cut(pi, lim, mtop[t], mx1, 3.0))
                else:
                    starts.append(choose_cut(pi, mbot[rtops[ri - 1]], mtop[t], mx1))
            # alternativa que é uma figura com o "(A)" no meio da altura: a faixa começa no topo da figura
            pims = pdf.pages[pi].images
            for ri, t in enumerate(rtops):
                tops = [im["top"] for im in pims for _, w in rows[t]
                        if im["x0"] > w["x0"] and im["top"] < w["top"] < im["bottom"] and im["bottom"] - im["top"] > 20]
                if tops:
                    floor = mbot[rtops[ri - 1]] if ri else y0
                    starts[ri] = max(floor + 1, min(starts[ri], min(tops) - 2))
            # observação depois das alternativas (texto que volta à margem esquerda, após um espaço): vai no enunciado
            tail_y = None
            if rtops:
                lastb = mbot[rtops[-1]]
                tw = sorted((w for w in words(pi) if lastb + 6 < w["top"] < y1 and w["x0"] < mx1 - 1), key=lambda w: w["top"])
                for w in tw:
                    note = re.match(r"(Obs|OBS|Observa|Dado|DADO|Nota|NOTA|•)", w["text"])
                    if (note and blank_above(pi, w["top"] - 1, 5)) or blank_above(pi, w["top"] - 1, 12):
                        tail_y = scan_up(pi, w["top"], lastb)
                        break
            # o topo do 1º bloco não pode subir além do texto do enunciado que está acima, bem perto
            st_end = starts[0] if starts else y1
            st_parts.append(tight(crop(pi, y0, st_end)))
            tx.append(text_of(pi, y0, st_end))
            if tail_y:
                st_parts.append(tight(crop(pi, tail_y, y1)))
                tx.append(text_of(pi, tail_y, y1))
                y1 = tail_y
            ops = {}
            for ri, rt in enumerate(rtops):
                ry0 = starts[ri]
                ry1 = starts[ri + 1] if ri + 1 < len(rtops) else y1
                items = sorted(rows[rt], key=lambda lw: lw[1]["x0"])
                bx0, bx1 = box_x(pi)
                if len(items) == 1:
                    # alternativa sozinha na linha: largura toda (as linhas quebradas voltam à margem), sem o "(A)"
                    L, w = items[0]
                    # faixa um pouco maior (expoentes/índices que encostam na linha vizinha), apagando as palavras das vizinhas
                    ey0, ey1 = ry0 - 3, (ry1 + 3 if ri + 1 < len(rtops) else ry1)
                    a = crop(pi, ey0, ey1)
                    oy, ox = int(ey0 * S) + 4, int((bx0 + 2.5) * S)

                    def wipe(v, pad=1.5):
                        a[max(0, int((v["top"] - pad) * S) - oy):max(0, int((v["bottom"] + pad) * S) - oy),
                          max(0, int((v["x0"] - pad) * S) - ox):max(0, int((v["x1"] + pad) * S) - ox)] = 255
                    wipe(w, 1)
                    for v in words(pi):
                        cy = (v["top"] + v["bottom"]) / 2
                        if v["bottom"] > ey0 and v["top"] < ey1 and not (ry0 <= cy <= ry1):
                            wipe(v, 0.3)
                    ops[L] = (tight(a, 6), text_of(pi, ry0, ry1, w["x1"]))
                    continue
                for k, (L, w) in enumerate(items):
                    xa = w["x1"] + 1.5
                    xb = items[k + 1][1]["x0"] - 3 if k + 1 < len(items) else bx1 - 3
                    a = crop(pi, ry0, ry1, xa, xb)
                    ops[L] = (tight(a, 6), text_of(pi, ry0, ry1, xa, xb))
            break
        st_parts.append(tight(crop(pi, y0, y1)))
        tx.append(text_of(pi, y0, y1))
    else:
        ops = {}
    st = save(stack(st_parts), f"q{n:02d}")
    op = [save(ops[L][0], f"q{n:02d}-{L}") if L in ops else "" for L in "ABCDE"]
    otx = [ops[L][1] if L in ops else "" for L in "ABCDE"]
    if not st:
        problems.append((n, "sem enunciado"))
    questions.append({"n": n, "st": st, "op": op, "tx": re.sub(r"\s+", " ", " ".join(tx) + " " + " ".join(otx)).strip()})

json.dump({"questions": questions}, open(f"{OUT}/{Y}.json", "w"), ensure_ascii=False)
print(Y, len(questions), "questões", problems)
