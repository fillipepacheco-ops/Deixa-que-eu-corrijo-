"""
ITA 1ª fase: recorta cada questão fiel ao original.

  enunciado  -> uma imagem (sem o rótulo "Questão N."), figuras ao lado das alternativas vão junto
  A–E        -> uma imagem por alternativa (sem o "A ( )")
  textos-base / constantes entre as questões -> grupos (ctx)

    python3 extract.py ANO
Saída: out/ANO.json e out/img/ANO/*.png
"""
import json, os, re, sys
import numpy as np
from PIL import Image
sys.path.insert(0, os.path.dirname(__file__))
from common import fold, SUBJ

Y = sys.argv[1]
P = json.load(open(f"/tmp/ita/words/{Y}.json"))
NP = len(P)
OUT = "/tmp/ita/out"
IMG = f"{OUT}/img/{Y}"
os.makedirs(IMG, exist_ok=True)
DPI = 200
MM = 25.4 / DPI

_pages = {}
def page(pi):
    if pi not in _pages:
        _pages[pi] = np.array(Image.open(f"/tmp/ita/pages/{Y}/p{pi + 1:03d}.png").convert("L"))
    return _pages[pi]

def ink(a):
    return a < 170

H, W = page(0).shape

# ---------------------------------------------------------------- linhas de texto
def lines_of(ws):
    ws = sorted(ws, key=lambda w: (w[2] + w[4]) / 2)
    L = []
    for w in ws:
        cy = (w[2] + w[4]) / 2
        for l in L:
            ov = min(w[4], l["y1"]) - max(w[2], l["y0"])
            if l["y0"] - 2 <= cy <= l["y1"] + 2 and ov > 0.35 * min(w[4] - w[2], l["y1"] - l["y0"]):
                l["w"].append(w); l["y0"] = min(l["y0"], w[2]); l["y1"] = max(l["y1"], w[4]); break
        else:
            L.append({"w": [w], "y0": w[2], "y1": w[4]})
    for l in L:
        l["w"].sort(key=lambda w: w[1])
        l["x0"] = l["w"][0][1]
        l["text"] = " ".join(w[0] for w in l["w"])
    L.sort(key=lambda l: l["y0"])
    return L

LINES = [lines_of(ws) for ws in P]

# rodapé (número da página) e margens
def body(pi):
    ws = P[pi]
    a = ink(page(pi))
    rows = np.where(a.any(axis=1))[0]
    if not len(rows):
        return H - 40
    # número da página: dígitos centralizados, abaixo de toda a tinta do corpo
    low = max((w[4] for w in ws), default=0)
    cand = [w for w in ws if w[2] > H * 0.85 and re.fullmatch(r"\d{1,2}", w[0]) and w[4] >= low - 6
            and not any(v is not w and abs(v[2] - w[2]) < 15 for v in ws)]
    lowest_ink = rows[-1]
    for w in sorted(cand, key=lambda w: -w[2]):
        if w[4] >= lowest_ink - 8:
            # nada de tinta entre o corpo e o número? usa o topo do número
            return w[2] - 10
    # sem número de página reconhecido: tinta isolada no rodapé (bloco pequeno centralizado)
    band = a[int(H * 0.9):]
    rr = np.where(band.any(axis=1))[0]
    if len(rr):
        y0 = int(H * 0.9) + rr[0]
        blk = a[y0:]
        cols = np.where(blk.any(axis=0))[0]
        if len(cols) and cols[-1] - cols[0] < 90:
            # confere que acima dele há um vão
            above = a[y0 - 40: y0]
            if not above.any():
                return y0 - 10
    return H - 30

FOOT = [body(i) for i in range(NP)]
allx = [l["x0"] for L in LINES for l in L if len(l["w"]) > 4]
LEFT = int(np.percentile(allx, 5)) if allx else 150

# ---------------------------------------------------------------- elementos em ordem de leitura
ELS = []  # (pi, y, kind, data)
first_q = None
PLEFT = []
for pi, L in enumerate(LINES):
    xs = [l["x0"] for l in L if len(l["w"]) >= 4]
    PLEFT.append(min(xs) if xs else LEFT)
for pi, L in enumerate(LINES):
    ws = P[pi]
    for w in ws:
        f = fold(w[0])
        m = re.fullmatch(r"questao(\d{1,2})\.?", f)
        lx1 = w[3]
        if m:
            n = int(m.group(1))
        elif f == "questao":
            right = [v for v in ws if 0 <= v[1] - w[3] < 45 and abs(v[2] - w[2]) < 12 and re.fullmatch(r"\d{1,2}\.?", fold(v[0]))]
            if not right:
                continue
            n = int(fold(right[0][0]).rstrip(".")); lx1 = right[0][3]
        else:
            continue
        line = next((l for l in L if w in l["w"]), None)
        if line is None or line["w"][0] is not w:
            continue
        ELS.append((pi, w[2], "q", {"n": n, "lx1": lx1, "line": line}))
        if first_q is None: first_q = pi
    for l in L:
        joined = fold("".join(w[0] for w in l["w"]))
        if joined in SUBJ:
            ELS.append((pi, l["y0"], "h", {"s": SUBJ[joined]}))
ELS = [e for e in ELS if e[0] >= first_q or e[2] == "h" and e[0] >= first_q - 0]
# cabeçalhos antes da primeira página de questões (capa) saem
ELS = [e for e in ELS if not (e[0] < first_q)]
ELS.sort(key=lambda e: (e[0], e[1]))

# números de questão em ordem crescente (descarta citações "Questão 20" no meio do texto)
clean, last = [], 0
for e in ELS:
    if e[2] == "q":
        if e[3]["n"] != last + 1:
            continue
        last = e[3]["n"]
    clean.append(e)
ELS = clean
QN = [e[3]["n"] for e in ELS if e[2] == "q"]
assert QN == list(range(1, len(QN) + 1)), QN

# ---------------------------------------------------------------- trechos (página, y0, y1) entre elementos
def span(a, b):
    """do elemento a (pi,y) até b (pi,y), cortando por página."""
    (p0, y0), (p1, y1) = a, b
    segs = []
    for pi in range(p0, p1 + 1):
        top = y0 if pi == p0 else 40
        bot = y1 if pi == p1 else FOOT[pi]
        if bot - top > 8:
            segs.append([pi, int(top), int(bot)])
    return segs

def is_blankish(pi):
    return len(P[pi]) < 8

END = None
for pi in range(ELS[-1][0], NP):
    if pi > ELS[-1][0] and (is_blankish(pi) or any("rascunho" in fold(w[0]) for w in P[pi])):
        break
    END = (pi, FOOT[pi])

INTRO = re.compile(r"^(as questoes|a questao|para as questoes|texto|text|leia|read|considere o texto|instrucoes|instructions|quando (necessario|precisar)|constantes|dados)", re.I)

# ---------------------------------------------------------------- alternativas
MK = re.compile(r"^([A-E])(\(\)?|\(\s*\)|\(\).*|\(\S{0,3})?$")

def _cands(pi):
    """(letra, word, fim_do_parentese_ou_None) da página"""
    ws = sorted(P[pi], key=lambda w: (w[2], w[1]))
    out = []
    for w in ws:
        m = MK.match(w[0])
        if not m:
            continue
        nxt = [v for v in ws if 0 <= v[1] - w[3] < 95 and abs(v[2] - w[2]) < 14]
        nxt.sort(key=lambda v: v[1])
        t = w[0]
        if len(t) == 1:
            if not nxt or not nxt[0][0][:1] in "()":
                continue
        end = None
        if t.endswith("()") or t.endswith(")"):
            end = w[3]
        elif nxt and nxt[0][0] in ("()", ")", "( )"):
            end = nxt[0][3]
        elif nxt and nxt[0][0] == "(" and len(nxt) > 1 and nxt[1][0] == ")":
            end = nxt[1][3]
        out.append((m.group(1), w, end))
    return out

# ---------- marcadores pela imagem: o "( )" é sempre o mesmo desenho; a letra na frente é comparada com modelos
import cv2
def _clean_examples():
    ex = {}
    for pi in range(NP):
        ws = P[pi]
        for i, w in enumerate(ws[:-2]):
            if len(w[0]) == 1 and w[0] in "ABCDE" and ws[i + 1][0] == "(" and ws[i + 2][0] == ")" \
               and 0 <= ws[i + 1][1] - w[3] < 40 and 0 < ws[i + 2][1] - ws[i + 1][3] < 60 and abs(ws[i + 1][2] - w[2]) < 12:
                ex.setdefault(w[0], []).append((pi, w, ws[i + 1], ws[i + 2]))
    # OCR "A(" + ")" : separa a letra do "("
    for pi in range(NP):
        ws = P[pi]
        for i, w in enumerate(ws[:-1]):
            if len(w[0]) == 2 and w[0][0] in "ABCDE" and w[0][1] == "(" and ws[i + 1][0] == ")" and 0 < ws[i + 1][1] - w[3] < 60 and abs(ws[i + 1][2] - w[2]) < 12:
                if len(ex.get(w[0][0], [])) >= 3:
                    continue
                pw_ = 11
                let = [w[0][0], w[1], w[2], w[3] - pw_ - 4, w[4]]
                op = ["(", w[3] - pw_, w[2], w[3], w[4]]
                ex.setdefault(w[0][0], []).append((pi, let, op, ws[i + 1]))
    return ex

EX = _clean_examples()
PAREN = None
LET = {}
if EX:
    # o "( )" mais comum (mediana das medidas)
    allx = [e for v in EX.values() for e in v]
    pw = int(np.median([c[3] - o[1] for _, _, o, c in allx])) + 4
    ph = int(np.median([max(o[4], c[4]) - min(o[2], c[2]) for _, _, o, c in allx])) + 4
    dx = int(np.median([o[1] - w[1] for _, w, o, c in allx]))  # letra -> "("
    pi, w, o, c = allx[len(allx) // 2]
    yy = min(o[2], c[2]) - 2
    PAREN = page(pi)[yy: yy + ph, o[1] - 2: o[1] - 2 + pw].copy()
    for L, v in EX.items():
        pi, w, o, c = v[0]
        LET[L] = page(pi)[w[2] - 3: w[4] + 3, w[1] - 3: w[3] + 3].copy()
    MW = dx + pw
else:
    MW = 80.0

_imk = {}
SCAN = Y in ('2020',)
def img_markers(pi):
    if pi in _imk:
        return _imk[pi]
    out = []
    if PAREN is not None and len(LET) == 5:
        a = page(pi)
        best_s, best_v, R = 1.0, -1, None
        for sc in ([1.0] if not SCAN else [0.88, 0.9, 0.92, 0.94, 0.96, 0.98, 1.0, 1.02, 1.04, 1.06, 1.08, 1.1, 1.12]):
            t = PAREN if sc == 1.0 else cv2.resize(PAREN, None, fx=sc, fy=sc)
            r = cv2.matchTemplate(a, t, cv2.TM_CCOEFF_NORMED)
            v = float(r.max())
            if v > best_v:
                best_s, best_v, R = sc, v, r
        sc = best_s
        th, tw = int(PAREN.shape[0] * sc), int(PAREN.shape[1] * sc)
        ys, xs = np.where(R > 0.72)
        hits = sorted(zip(R[ys, xs], xs, ys), reverse=True)
        taken = []
        for v_, x, y in hits:
            if any(abs(x - tx) < tw // 2 and abs(y - ty) < th // 2 for tx, ty in taken):
                continue
            taken.append((x, y))
            lx = int(x + 2 - dx * sc)
            best, bl = 0, None
            for L, t in LET.items():
                t = t if sc == 1.0 else cv2.resize(t, None, fx=sc, fy=sc)
                win = a[max(0, y - 10): y + th + 10, max(0, lx - 16): lx + t.shape[1] + 16]
                if win.shape[0] < t.shape[0] or win.shape[1] < t.shape[1]:
                    continue
                v = cv2.matchTemplate(win, t, cv2.TM_CCOEFF_NORMED).max()
                if v > best:
                    best, bl = v, L
            if bl and best > 0.55:
                out.append((bl, lx, y, y + th, x + tw))
    _imk[pi] = out
    return out

_cmk = {}
def comp_markers(pi):
    """'X ( )' pela forma: dois parênteses iguais, vazios por dentro, e uma maiúscula logo antes."""
    if pi in _cmk:
        return _cmk[pi]
    a = (page(pi) < 150).astype(np.uint8)
    n, lab, st, _ = cv2.connectedComponentsWithStats(a, 8)
    C = [tuple(st[i][:4]) for i in range(1, n) if st[i][4] > 15]
    def bulge(c):
        """>0: '(' (meio mais à esquerda que as pontas); <0: ')'"""
        x, y, w, h = c
        sub = a[y: y + h, x: x + w]
        def cx(r0, r1):
            rr = sub[r0:r1]
            xs = np.where(rr.any(axis=0))[0]
            if not len(xs): return None
            cols = rr.sum(axis=0)
            return float((cols * np.arange(w)).sum() / max(1, cols.sum()))
        t, m, b = cx(0, h // 5), cx(2 * h // 5, 3 * h // 5), cx(4 * h // 5, h)
        if None in (t, m, b): return 0
        return (t + b) / 2 - m
    par = [c for c in C if 20 <= c[3] <= 55 and 3 <= c[2] <= 17 and c[3] > 2.2 * c[2]]
    BUL = {c: bulge(c) for c in par}
    par.sort(key=lambda c: (c[1], c[0]))
    out = []
    used = set()
    for i, p in enumerate(par):
        for q in par:
            if q is p or abs(q[1] - p[1]) > 5 or abs(q[3] - p[3]) > 5:
                continue
            gap = q[0] - (p[0] + p[2])
            if not (5 <= gap <= 50):
                continue
            if BUL[p] < max(1.0, p[2] * 0.15) or BUL[q] > -max(1.0, q[2] * 0.15):
                continue
            # vazio entre os parênteses
            inner = a[p[1] + 2: p[1] + p[3] - 2, p[0] + p[2] + 1: q[0]]
            if inner.sum() > 4:
                continue
            # letra antes
            lets = [c for c in C if 0 <= p[0] - (c[0] + c[2]) <= 110 and 0.45 * p[3] <= c[3] <= 0.88 * p[3]
                    and 0.35 <= c[2] / c[3] <= 1.3 and c[1] >= p[1] - 2 and c[1] + c[3] <= p[1] + p[3] + 2]
            if not lets:
                continue
            L = max(lets, key=lambda c: c[0])
            key = (p[0], p[1])
            if key in used:
                continue
            used.add(key)
            out.append(("?", int(L[0]), int(p[1]), int(p[1] + p[3]), int(q[0] + q[2])))
            break
    _cmk[pi] = out
    return out

def markers(segs):
    """marcadores A–E dentro dos trechos: {letra: (letra, pi, None, x0, x_fim, top, bottom)}"""
    found = []
    for pi, y0, y1 in segs:
        im = img_markers(pi)
        for L, x0, t, b, end in im:
            if y0 - 2 <= t < y1:
                found.append((L, pi, None, x0, end, t - 2, b + 2))
        for L, w, end in _cands(pi):
            if y0 - 2 <= w[2] < y1 and not any(f[1] == pi and abs(f[3] - w[1]) < 25 and abs(f[5] - w[2]) < 15 for f in found):
                found.append((L, pi, None, w[1], w[1] + MW, w[2] - 2, w[4] + 2))
    comp = []
    for pi, y0, y1 in segs:
        for L, x0, t, b, end in comp_markers(pi):
            if y0 - 2 <= t < y1:
                comp.append(("?", pi, None, x0, end, t - 2, b + 2))
    order0 = [s[0] for s in segs]
    if len(comp) >= 5:
        # usa a forma (mais confiável) quando acha as cinco
        found = comp
    found.sort(key=lambda f: (order0.index(f[1]), f[5], f[3]))
    best = {}
    for f in found:
        if f[0] != "?":
            best[f[0]] = f
    if len(best) < 5 and len(found) >= 5:
        # pela posição: as últimas 5 marcas, em ordem de coluna (A,B | C,D | E)
        pos = []
        for f in found:
            if not any(g[1] == f[1] and abs(g[3] - f[3]) < 20 and abs(g[5] - f[5]) < 12 for g in pos):
                pos.append(f)
        last5 = pos[-5:]
        order = [s[0] for s in segs]
        cols = []
        for f in sorted(last5, key=lambda f: f[3]):
            for c in cols:
                if c[0] == f[1] and abs(c[1] - f[3]) < 35:
                    break
            else:
                cols.append((f[1], f[3]))
        def ck(f):
            ci = next(i for i, c in enumerate(cols) if c[0] == f[1] and abs(c[1] - f[3]) < 35)
            return (order.index(f[1]), ci, f[5])
        lay = sorted(last5, key=ck)
        # a 1ª tem de ser a mais alta-à-esquerda e todas perto (mesma área de alternativas)
        best = {L: (L,) + f[1:] for L, f in zip("ABCDE", lay)}
    # faltou letra (OCR embaralhou "B ( )" com a fórmula): procura palavra que começa com a letra
    # alinhada numa coluna de marcadores já achada, numa altura ainda livre nessa coluna
    if 3 <= len(best) < 5:
        cols = [v[3] for v in best.values()]
        for L in "ABCDE":
            if L in best:
                continue
            opts = []
            for pi, y0, y1 in segs:
                for w in P[pi]:
                    if w[0][:1] == L and y0 <= w[2] < y1 and any(abs(w[1] - c) < 18 for c in cols):
                        if not any(v[1] == pi and abs(v[3] - w[1]) < 18 and abs(v[5] - w[2]) < 15 for v in best.values()):
                            opts.append((L, pi, None, w[1], w[1] + MW, w[2] - 2, w[4] + 2))
            if opts:
                # depois da primeira alternativa achada
                first = min(best.values(), key=lambda v: ([s[0] for s in segs].index(v[1]), v[5]))
                opts = [o for o in opts if (o[1], o[5]) >= (first[1], first[5] - 5)]
                if opts:
                    best[L] = opts[-1]
    return best

def trim(a, box, gap_x=70, gap_y=55, start_x=None):
    """bbox da tinta dentro de box, cortando em vãos grandes a partir do começo."""
    x0, y0, x1, y1 = [int(v) for v in box]
    sub = a[y0:y1, x0:x1]
    if sub.size == 0 or not sub.any():
        return None
    cols = sub.any(axis=0)
    xs = np.where(cols)[0]
    # caminha da esquerda: para no primeiro vão > gap_x
    end = xs[0]
    for x in xs[1:]:
        if x - end > gap_x:
            break
        end = x
    cx0, cx1 = xs[0], end + 1
    rows = sub[:, cx0:cx1].any(axis=1)
    ys = np.where(rows)[0]
    endy = ys[0]
    for yy in ys[1:]:
        if yy - endy > gap_y:
            break
        endy = yy
    return (x0 + cx0, y0 + ys[0], x0 + cx1, y0 + endy + 1)


def drop_edge_bits(img):
    """apaga pedaços cortados de linhas vizinhas: peças que encostam na borda de cima ou de baixo do recorte"""
    m = ink(img).astype(np.uint8)
    if not m.any():
        return img
    n, lb, st, _ = cv2.connectedComponentsWithStats(m, 8)
    out = img.copy()
    Hh = img.shape[0]
    for i in range(1, n):
        x, y, w, h = st[i][:4]
        if (y <= 0 or y + h >= Hh) and h < 0.45 * Hh and h < 22:
            out[lb == i] = 255
    return out

def clean_bands(img, bottom=True):
    """tira restos de linhas vizinhas: faixa fina no topo (pernas da linha de cima) e
    faixa cortada no pé (topo da linha de baixo)."""
    m = ink(img).any(axis=1)
    bands, i = [], 0
    while i < len(m):
        if m[i]:
            j = i
            while j < len(m) and m[j]: j += 1
            bands.append([i, j]); i = j
        else:
            i += 1
    if len(bands) < 2:
        return img
    hs = sorted(b[1] - b[0] for b in bands)
    med = hs[len(hs) // 2]
    y0, y1 = 0, len(m)
    b0, b1 = bands[0], bands[1]
    if b0[1] - b0[0] < 9 and b1[0] - b0[1] >= 4:
        y0 = b1[0]
    bl, bp = bands[-1], bands[-2]
    if bottom and (len(bands) > 2 or y0 == 0):
        if bl[1] >= len(m) - 2 and bl[1] - bl[0] < 0.6 * med and bl[0] - bp[1] >= 3:
            y1 = bp[1]
    out = img[y0:y1]
    mm = ink(out)
    if not mm.any():
        return img
    ys = np.where(mm.any(axis=1))[0]
    return out[ys[0]: ys[-1] + 1]

def save(img, name):
    path = f"{IMG}/{name}.png"
    Image.fromarray(img).save(path, optimize=True)
    return f"/banco/ita/{Y}/{name}.png", round(img.shape[1] * MM, 1)

def pad(img, p=6):
    return np.pad(img, p, constant_values=255)

def stack(parts, gap=14):
    parts = [p for p in parts if p is not None and p.size]
    if not parts:
        return None
    w = max(p.shape[1] for p in parts)
    out = []
    for i, p in enumerate(parts):
        if i:
            out.append(np.full((gap, w), 255, np.uint8))
        out.append(np.pad(p, ((0, 0), (0, w - p.shape[1])), constant_values=255))
    return np.vstack(out)

def crop_region(pi, y0, y1, x0=None, x1=None, mask=None):
    a = page(pi)
    x0 = PLEFT[pi] - 40 if x0 is None else x0
    x1 = W - 12 if x1 is None else x1
    sub = a[int(y0):int(y1), int(x0):int(x1)].copy()
    if mask is not None:
        sub[mask[int(y0):int(y1), int(x0):int(x1)]] = 255
    m = ink(sub)
    if not m.any():
        return None
    ys = np.where(m.any(axis=1))[0]; xs = np.where(m.any(axis=0))[0]
    return sub[ys[0]: ys[-1] + 1, xs[0]: xs[-1] + 1]

def text_in(segs, cut=None):
    out = []
    for pi, y0, y1 in segs:
        for l in LINES[pi]:
            if y0 - 2 <= l["y0"] < y1:
                out.append(l["text"])
    return " ".join(out)

# ---------------------------------------------------------------- monta
questions, groups, problems = [], [], []
subject = None
cur_group = None  # (gid, ate_questao ou None, materia)
els = ELS + [(END[0], END[1] + 1, "end", {})]

def group_from(segs, subj, first_n):
    global cur_group
    parts = []
    for pi, y0, y1 in segs:
        parts.append(crop_region(pi, y0, y1))
    img = stack(parts, gap=20)
    if img is None:
        return
    gid = f"ita{Y}-t{len(groups) + 1}"
    path, mm = save(pad(img), f"t{len(groups) + 1:02d}")
    txt = text_in(segs)
    ft = "".join(fold(w) for w in txt.split()[:60])
    m = re.search(r"questoes(?:de)?(\d{1,2})(?:a|e)(\d{1,2})", ft)
    m1 = re.search(r"questao(\d{1,2})(?:refere|e|$)", ft) if not m else None
    rng = (int(m.group(1)), int(m.group(2))) if m else ((int(m1.group(1)), int(m1.group(1))) if m1 else None)
    groups.append({"id": gid, "st": f"[[img:{path}|{min(mm, 180)}]]", "tx": txt, "subj": subj, "range": rng})
    cur_group = (gid, rng, subj)

for k in range(len(els) - 1):
    e, nx = els[k], els[k + 1]
    pi, y, kind, d = e
    if kind == "h":
        subject = d["s"]
        cur_group = None
        segs = span((pi, y + 50), (nx[0], nx[1] - 6))
        # conteúdo entre o cabeçalho e a 1ª questão = constantes/texto da matéria
        if segs and any(crop_region(*s) is not None for s in segs) and len(text_in(segs)) > 20:
            group_from(segs, subject, None)
        continue
    if kind != "q":
        continue
    n = d["n"]
    segs = span((pi, y - 6), (nx[0], nx[1] - 6))
    mk = markers(segs)
    if sorted(mk) != list("ABCDE"):
        problems.append((n, "alternativas", sorted(mk)))
    # depois da última linha de alternativa: texto-base de um grupo novo?
    if mk:
        lastpi = max(v[1] for v in mk.values())
        lasty = max(v[5] for v in mk.values() if v[1] == lastpi)
        mx0 = min(v[3] for v in mk.values())
        cut = None
        for s in segs:
            if s[0] < lastpi:
                continue
            prev_bottom = None
            for l in LINES[s[0]]:
                if not (s[1] <= l["y0"] < s[2]) or (s[0] == lastpi and l["y0"] <= lasty + 4):
                    if s[0] == lastpi and l["y0"] <= lasty + 4: prev_bottom = l["y1"]
                    continue
                t = fold(l["text"].replace(" ", "")) if False else l["text"]
                ft = " ".join(fold(w[0]) for w in l["w"])
                gapped = prev_bottom is not None and l["y0"] - prev_bottom > 1.3 * (l["y1"] - l["y0"])
                if INTRO.match(ft) or (l["x0"] <= mx0 + 6 and gapped and not MK.match(l["w"][0][0])):
                    cut = (s[0], l["y0"] - 6)
                    break
                prev_bottom = l["y1"]
            if cut:
                break
        if cut:
            qsegs = span((pi, y - 6), cut)
            gsegs = span(cut, (nx[0], nx[1] - 6))
        else:
            qsegs, gsegs = segs, []
    else:
        qsegs, gsegs = segs, []

    # grupo que vale para esta questão
    ctx = None
    if cur_group and cur_group[2] == subject:
        gid, rng, _ = cur_group
        if rng is None or rng[0] <= n <= rng[1]:
            ctx = gid

    # ---- alternativas: faixa vertical de cada uma pela tinta (frações sobem acima do "A ( )")
    def vband(A, x0, x1, yc, ylo, yhi, gap=12):
        x0, x1 = int(max(0, x0)), int(min(W, x1))
        ylo, yhi, yc = int(max(0, ylo)), int(min(H, yhi)), int(yc)
        rows = A[ylo:yhi, x0:x1].any(axis=1)
        i = yc - ylo; run = 0; top = ylo
        while i > 0:
            i -= 1
            if rows[i]: run = 0
            else:
                run += 1
                if run >= gap: top = ylo + i + gap; break
        i = yc - ylo; run = 0; bot = yhi
        while i < len(rows) - 1:
            i += 1
            if rows[i]: run = 0
            else:
                run += 1
                if run >= gap: bot = ylo + i - gap + 1; break
        return top, bot
    mask = {}
    ops = []
    cell_top = {}
    BAND = {}
    if sorted(mk) == list("ABCDE"):
        fc = {pg: min(v[3] for v in mk.values() if v[1] == pg) for pg in {v[1] for v in mk.values()}}
        order_L = sorted("ABCDE", key=lambda L: (0 if abs(mk[L][3] - fc[mk[L][1]]) < 30 else 1, L))
        res = {}
        # alternativas em prosa numa coluna só: corte simples de um marcador ao seguinte
        xs_all = [v[3] for v in mk.values()]
        prose = False
        if max(xs_all) - min(xs_all) < 30:
            first_t = min((v[1], v[5]) for v in mk.values())
            nwords = 0
            per = []
            for v in mk.values():
                c_ = 0
                for w in P[v[1]]:
                    if v[5] - 6 <= w[2] <= v[6] + 4 and v[4] - 5 < w[1] < v[4] + 700 and re.fullmatch(r"[A-Za-zÀ-ÿ'’-]{3,}[.,;:]?", w[0]):
                        c_ += 1
                per.append(c_)
            prose = sum(per) >= 5 * 3 and min(per) >= 1
        if prose:
            for L in "ABCDE":
                letter, mpi, line, mx, mend, top, bot = mk[L]
                same_pg = sorted([v for v in mk.values() if v[1] == mpi], key=lambda v: v[5])
                nxt = [v for v in same_pg if v[5] > top + 10]
                seg = [s_ for s_ in qsegs if s_[0] == mpi] or [s_ for s_ in segs if s_[0] == mpi]
                y_end = (nxt[0][5] - 3) if nxt else (seg[-1][2] if seg else bot + 200)
                A = ink(page(mpi))
                if not nxt:
                    _, y_end = vband(A, mx - 4, W - 12, (top + bot) / 2, top - 10, y_end)
                    y_end += 8
                y_beg = top - 9
                xs0 = int(max(0, mx - 8))
                # borda direita da coluna de texto da questão (figura ao lado fica de fora)
                wr = [w[3] for w in P[mpi] if y_beg - 2 <= w[2] < y_end and w[1] >= mend - 20
                      and (w[4] - w[2]) < 1.6 * max(1, (w[3] - w[1])) + 10 and (w[4] - w[2]) < 70]
                col_r = int(max(wr)) + 14 if wr else W - 12
                sub = page(mpi)[int(y_beg):int(y_end), xs0: min(W - 12, col_r)].copy()
                # a linha do marcador começa depois do ")"; as linhas seguintes podem começar um pouco antes
                sub[: int(bot + 3 - y_beg), : int(mend + 4 - xs0)] = 255
                sub = drop_edge_bits(sub)
                m_ = ink(sub)
                if not m_.any():
                    res[L] = ""; problems.append((n, "alternativa vazia", L)); continue
                yy = np.where(m_.any(axis=1))[0]; xx = np.where(m_.any(axis=0))[0]
                # para num vão horizontal grande (figura ao lado do texto)
                end_ = xx[0]
                for x_ in xx[1:]:
                    if x_ - end_ > 45: break
                    end_ = x_
                sub2 = sub[:, xx[0]: end_ + 1]
                yy = np.where(ink(sub2).any(axis=1))[0]
                img = clean_bands(sub2[yy[0]: yy[-1] + 1])
                p, mm = save(pad(img, 5), f"q{n:02d}-{L}")
                res[L] = f"[[img:{p}|{mm}]]"
                mm_ = mask.setdefault(mpi, np.zeros(page(mpi).shape, bool))
                mm_[int(y_beg): int(y_end), max(0, int(mx) - 6): xs0 + int(xx[0]) + sub2.shape[1] + 6] = True
                cell_top[mpi] = min(cell_top.get(mpi, 10**9), int(y_beg))
            order_L = []
        for L in order_L:
            letter, mpi, line, mx, mend, top, bot = mk[L]
            yc = (top + bot) / 2
            same_pg = [v for v in mk.values() if v[1] == mpi]
            col = [v for v in same_pg if abs(v[3] - mx) < 30]
            below = [(v[5] + v[6]) / 2 for v in col if v[5] > top + 10]
            above = [(v[5] + v[6]) / 2 for v in col if v[5] < top - 10]
            seg = [s_ for s_ in qsegs if s_[0] == mpi] or [s_ for s_ in segs if s_[0] == mpi]
            A_ = ink(page(mpi))
            xr_ = None
            def cut_between(c1, lower_top):
                """corte entre duas alternativas da mesma coluna. Se há tinta logo acima do marcador de baixo
                (numerador, parêntese grande), sobe dentro da largura desse bloco até um vão; senão corta ali."""
                xb_full = int(min(W, (min(right) - 10) if right else W - 12))
                lim = int(c1 + 8)
                y0r, y1r = max(0, int(lower_top) - 6), int(lower_top) - 1
                x0w = int(mend + 2); x1w = int(min(xb_full, mend + 420))
                row = A_[y0r:y1r, x0w:x1w].any(axis=0) if x1w > x0w else np.zeros(0, bool)
                if not row.any():
                    return max(lim, int(lower_top) - 4)
                cols = np.where(row)[0]
                c0 = cols[0]; c1_ = c0
                for c in cols[1:]:
                    if c - c1_ > 40: break
                    c1_ = c
                xa, xb = x0w + c0 - 10, x0w + c1_ + 10
                yy = int(lower_top); run = 0; last_ink = yy
                while yy > lim:
                    yy -= 1
                    if A_[yy, xa:xb].any():
                        run = 0; last_ink = yy
                    else:
                        run += 1
                        if run > 8: break
                return max(lim, last_ink - 2)
            right = [v[3] for v in same_pg if v[3] > mx + 40 and abs(((v[5] + v[6]) / 2) - yc) < 400]
            tops_below = [v[5] for v in col if v[5] > top + 10]
            tops_above = [(v[5], (v[5] + v[6]) / 2) for v in col if v[5] < top - 10]
            yhi = cut_between(yc, min(tops_below)) if below else (seg[-1][2] if seg else bot + 300)
            ylo = cut_between(max(tops_above)[1], top) if above else (seg[0][1] if seg else top - 300)
            if not above:
                # fim do enunciado: última linha que começa na margem acima da 1ª alternativa da página
                ftop = min(v[5] for v in same_pg)
                fmx = min(v[3] for v in same_pg)
                sl = [l["y1"] for l in LINES[mpi] if l["y0"] < ftop - 8 and l["y1"] <= ftop + 6 and l["x0"] <= fmx + 12
                      and l["y0"] >= ylo and not MK.match(l["w"][0][0])]
                if sl:
                    ylo = max(ylo, min(max(sl) + 2, top - 1))
            right = [v[3] for v in same_pg if v[3] > mx + 40 and abs(((v[5] + v[6]) / 2) - yc) < 400]
            # coluna seguinte que se sobrepõe verticalmente à faixa
            xr = min(right) - 10 if right else W - 12
            A = ink(page(mpi))
            sp0 = min([abs(c - yc) for c in above + below] + [999])
            if sp0 < 70:
                # linhas apertadas: texto de uma linha (sem frações) -> retângulo simples
                nxt_t = min(tops_below) if below else None
                y_beg = top - 11
                # numerador acima da linha: sobe enquanto houver tinta, sem passar da linha de cima
                prev_bot = max([v[6] for v in col if v[5] < top - 10], default=None)
                lim_up = (prev_bot + 3) if prev_bot is not None else max(ylo, top - 40)
                xa_, xb_ = int(mend + 2), int(min(xr, mend + 400))
                while y_beg - 1 > lim_up and A[int(y_beg) - 1, xa_:xb_].any():
                    y_beg -= 1
                if nxt_t is not None:
                    y_end = nxt_t - 3
                else:
                    seg_end = seg[-1][2] if seg else bot + 120
                    _, y_end = vband(A, mx - 4, xr, yc, top - 9, min(seg_end, bot + sp0 * 2), gap=12)
                    y_end += 8
                bb = trim(A, (mend + 4, y_beg, xr, y_end), gap_x=50, gap_y=10**6)
                if bb is not None:
                    x0, y0b, x1, y1b = bb
                    xs0 = int(max(0, min(x0 - 2, mx - 8)))
                    img = page(mpi)[int(y_beg): int(y_end), xs0: x1 + 3].copy()
                    img[: int(bot + 3 - y_beg), : max(0, int(mend + 4 - xs0))] = 255
                    img = drop_edge_bits(img)
                    m_ = ink(img)
                    yy = np.where(m_.any(axis=1))[0]; xx = np.where(m_.any(axis=0))[0]
                    img = clean_bands(img[yy[0]: yy[-1] + 1, xx[0]: xx[-1] + 1])
                    p, mm = save(pad(img, 5), f"q{n:02d}-{L}")
                    res[L] = f"[[img:{p}|{mm}]]"
                    mm_ = mask.setdefault(mpi, np.zeros(page(mpi).shape, bool))
                    mm_[int(y_beg): int(y_end), max(0, int(mx) - 6): x1 + 6] = True
                    cell_top[mpi] = min(cell_top.get(mpi, 10**9), int(y_beg))
                    BAND[L] = (y_beg, y_end)
                    continue
            # a faixa usa a área do conteúdo e também o próprio marcador
            t0, b0 = vband(A, mx - 4, xr, yc, ylo, yhi)
            # linha de alternativas: herda os limites da alternativa da 1ª coluna nessa linha
            firstcol = min(v[3] for v in same_pg)
            if abs(mx - firstcol) > 30:
                mates = [v for v in same_pg if abs(v[3] - firstcol) < 30 and abs((v[5] + v[6]) / 2 - yc) < 15]
                if mates:
                    tt, bb_ = BAND.get(mates[0][0], (None, None))
                    if tt is not None:
                        slack = int(1.3 * (bot - top)) + 6
                        if not above: t0 = max(t0, tt - slack)
                        if not below: b0 = min(b0, bb_ + slack)
            BAND[L] = (t0, b0)
            mid_lo = ylo if above else t0 - 1
            mid_hi = yhi if below else b0 + 1
            # componentes: cada glifo vai para a alternativa cujo centro está mais perto
            ry0 = int(max(0, (mid_lo - 90) if above else t0 - 2)); ry1 = int(min(H, (mid_hi + 90) if below else b0 + 2))
            rx0 = int(mend + 4); rx1 = int(xr)
            bb = None
            if rx1 > rx0 + 5 and ry1 > ry0 + 5:
                reg = A[ry0:ry1, rx0:rx1].astype(np.uint8)
                sp = min([abs(c - yc) for c in above + below] + [999])
                k_ = 9 if sp > 70 else 3
                dil = cv2.dilate(reg, np.ones((k_, k_), np.uint8))
                nl, lb, stt_, cen = cv2.connectedComponentsWithStats(dil, 8)
                lb = np.where(reg > 0, lb, 0)
                inband = lambda i: mid_lo <= ry0 + cen[i][1] < mid_hi
                bigc = [i for i in range(1, nl) if stt_[i][3] >= 28 or stt_[i][2] >= 80] if k_ == 9 else []
                def gapd(i, j):
                    ax0, ay0, aw, ah = stt_[i][:4]; bx0, by0, bw, bh = stt_[j][:4]
                    return max(0, bx0 - (ax0 + aw), ax0 - (bx0 + bw)) + max(0, by0 - (ay0 + ah), ay0 - (by0 + bh))
                sel = []
                for i in range(1, nl):
                    if i in bigc or not bigc:
                        if inband(i): sel.append(i)
                        continue
                    j = min(bigc, key=lambda j: gapd(i, j))
                    if gapd(i, j) < 60:
                        if inband(j): sel.append(i)
                    elif inband(i):
                        sel.append(i)
                if sel:
                    # da esquerda para a direita, para num vão grande
                    sel.sort(key=lambda i: stt_[i][0])
                    keep, right_edge = [], None
                    mh_ = bot - top
                    first_x = stt_[sel[0]][0]
                    sel = [i for i in sel if i == sel[0] or not (stt_[i][3] > 3.2 * mh_ and stt_[i][2] > 3 * mh_)]
                    for i in sel:
                        x0_, w_ = stt_[i][0], stt_[i][2]
                        if right_edge is not None and (x0_ - right_edge > 34 or (x0_ - right_edge > 18 and stt_[i][3] > 3.2 * mh_)):
                            break
                        keep.append(i); right_edge = max(right_edge or 0, x0_ + w_)
                    m_ = np.isin(lb, keep)
                    ys_, xs_ = np.where(m_)
                    gx0, gx1, gy0, gy1 = xs_.min(), xs_.max() + 1, ys_.min(), ys_.max() + 1
                    sub = page(mpi)[ry0 + gy0: ry0 + gy1, rx0 + gx0: rx0 + gx1].copy()
                    # apaga só o que é de outras peças (mantém tons claros/degradês da própria alternativa)
                    other = ((lb > 0) & ~m_)[gy0:gy1, gx0:gx1].astype(np.uint8)
                    other = cv2.dilate(other, np.ones((3, 3), np.uint8)) > 0
                    keepm = cv2.dilate(m_[gy0:gy1, gx0:gx1].astype(np.uint8), np.ones((5, 5), np.uint8)) > 0
                    sub[other & ~keepm] = 255
                    sub = clean_bands(sub, bottom=False)
                    bb = (rx0 + gx0, ry0 + gy0, rx0 + gx1, ry0 + gy1)
                    if gy1 - gy0 >= 8:
                        p, mm = save(pad(sub, 5), f"q{n:02d}-{L}")
                        res[L] = f"[[img:{p}|{mm}]]"
                        mm_ = mask.setdefault(mpi, np.zeros(page(mpi).shape, bool))
                        mm_[max(0, ry0 + gy0 - 2): ry0 + gy1 + 3, max(0, mx - 6): rx0 + gx1 + 6] = True
                        mm_[max(0, top - 4): bot + 4, max(0, mx - 6): int(mend) + 6] = True
                        cell_top[mpi] = min(cell_top.get(mpi, 10**9), ry0 + gy0, top - 2)
                        continue
            if bb is None or (bb[3] - bb[1] < 8):
                # alternativa desenhada abaixo do "A ( )" (gráficos)
                below_box = (mx - 40, bot + 4, xr, yhi)
                rows = A[int(bot + 4): int(yhi), int(max(0, mx - 40)): int(xr)].any(axis=1)
                if rows.any():
                    y_start = int(bot + 4) + int(np.argmax(rows))
                    t1, b1 = vband(A, mx - 5, xr, y_start + 2, bot + 4, yhi, gap=30)
                    # componentes conectados: cada traço é da coluna onde começa
                    x_lo = int(max(0, mx - 15)); x_hi = int((xr + 10 - 15) if right else W - 12)
                    band = A[t1: b1 + 1].astype(np.uint8)
                    nlab, lab, stt, _ = cv2.connectedComponentsWithStats(band, 8)
                    big = [i for i in range(1, nlab) if stt[i][2] * stt[i][3] > 1500]
                    mine = [i for i in big if x_lo <= stt[i][0] < x_hi]
                    def dist(i, j):
                        ax0, ay0, aw, ah = stt[i][:4]; bx0, by0, bw, bh = stt[j][:4]
                        dx_ = max(0, bx0 - (ax0 + aw), ax0 - (bx0 + bw)); dy_ = max(0, by0 - (ay0 + ah), ay0 - (by0 + bh))
                        return dx_ + dy_
                    keep = list(mine)
                    top_big = min((stt[j][1] for j in big), default=0)
                    for i in range(1, nlab):
                        if i in big or not big: continue
                        if stt[i][1] + stt[i][3] <= top_big + 6:
                            # rótulo acima dos desenhos (|B|): vai pela coluna
                            if x_lo <= stt[i][0] < x_hi: keep.append(i)
                            continue
                        j = min(big, key=lambda j: dist(i, j))
                        if j in mine: keep.append(i)
                    if keep:
                        sel = np.isin(lab, keep)
                        ys_, xs_ = np.where(sel)
                        gx0, gx1, gy0, gy1 = xs_.min(), xs_.max() + 1, ys_.min(), ys_.max() + 1
                        sub = page(mpi)[t1 + gy0: t1 + gy1, gx0: gx1].copy()
                        sub[~sel[gy0:gy1, gx0:gx1]] = 255
                        p, mm = save(pad(sub, 5), f"q{n:02d}-{L}")
                        res[L] = f"[[img:{p}|{mm}]]"
                        mm_ = mask.setdefault(mpi, np.zeros(page(mpi).shape, bool))
                        mm_[max(0, t0 - 2): t1 + gy1 + 3, max(0, mx - 6): gx1 + 6] = True
                        cell_top[mpi] = min(cell_top.get(mpi, 10**9), t0)
                        continue
            if bb is None:
                problems.append((n, "alternativa vazia", L)); res[L] = ""; continue
            x0, y0b, x1, y1b = bb
            img = page(mpi)[max(0, y0b - 4): y1b + 4, max(0, x0 - 2): x1 + 4]
            p, mm = save(pad(img, 3), f"q{n:02d}-{L}")
            res[L] = f"[[img:{p}|{mm}]]"
            mm_ = mask.setdefault(mpi, np.zeros(page(mpi).shape, bool))
            mm_[max(0, t0 - 2): b0 + 3, max(0, mx - 6): x1 + 6] = True
            cell_top[mpi] = min(cell_top.get(mpi, 10**9), t0)
        ops = [res.get(L, "") for L in "ABCDE"]
    else:
        ops = []

    # ---- enunciado: tudo antes da 1ª alternativa (+ figuras soltas na área das alternativas)
    if mk:
        fpi = min(v[1] for v in mk.values())
        fy = min(v[5] for v in mk.values() if v[1] == fpi)
        if fpi in cell_top:
            fy = min(fy, cell_top[fpi] + 2)
    else:
        fpi, fy = qsegs[-1][0], qsegs[-1][2]
    parts = []
    for s in qsegs:
        spi, y0, y1 = s
        if spi > fpi:
            # alternativas continuam em outra página: sobras (figuras) dessa página
            r = crop_region(spi, y0, y1, mask=mask.get(spi))
            if r is not None and r.shape[0] > 40 and r.shape[1] > 40: parts.append(r)
            continue
        if spi == fpi:
            # figura ao lado das alternativas: pega o desenho inteiro (também a parte acima do corte)
            PG = page(spi).copy()
            if spi == pi:
                ln = d["line"]
                lw = ln["w"][0]
                PG[max(0, lw[2] - 5): lw[4] + 2, max(0, ln["x0"] - 6): int(d["lx1"]) + 6] = 255
            A0 = ink(PG)
            if spi in mask: A0[mask[spi]] = False
            r0, r1 = int(y0), int(y1)
            reg = A0[r0:r1].astype(np.uint8)
            figmask = np.zeros_like(reg, bool)
            if reg.any():
                dil = cv2.dilate(reg, np.ones((15, 15), np.uint8))
                nl_, lb_, st_, _ = cv2.connectedComponentsWithStats(dil, 8)
                for i in range(1, nl_):
                    x_, y_, w_, h_ = st_[i][:4]
                    if y_ + h_ > (fy - r0) + 6 and (w_ > 40 or h_ > 40):
                        figmask |= (lb_ == i) & (reg > 0)
            fig = None
            if figmask.any() and figmask.sum() > 400:
                ys_, xs_ = np.where(figmask)
                fy0, fy1, fx0, fx1 = ys_.min(), ys_.max() + 1, xs_.min(), xs_.max() + 1
                figk = cv2.dilate(figmask.astype(np.uint8), np.ones((7, 7), np.uint8)) > 0
                oth = cv2.dilate(((reg > 0) & ~figmask).astype(np.uint8), np.ones((3, 3), np.uint8)) > 0
                fig = PG[r0 + fy0: r0 + fy1, fx0: fx1].copy()
                fig[(oth & ~figk)[fy0:fy1, fx0:fx1]] = 255
            # parte de cima (texto), sem os pixels da figura
            clean = PG.copy()
            if figmask.any():
                sub = clean[r0:r1]
                sub[cv2.dilate(figmask.astype(np.uint8), np.ones((5, 5), np.uint8)) > 0] = 255
            if spi in mask:
                clean[mask[spi]] = 255
            def crop_clean(ya, yb, xa=None):
                xa = PLEFT[spi] - 40 if xa is None else xa
                sub = clean[int(ya):int(yb), int(xa): W - 12]
                m_ = ink(sub)
                if not m_.any(): return None
                yy = np.where(m_.any(axis=1))[0]; xx = np.where(m_.any(axis=0))[0]
                return sub[yy[0]: yy[-1] + 1, xx[0]: xx[-1] + 1]
            if spi == pi:
                # rótulo "Questão N." já apagado em PG: recorta o bloco inteiro (figura ao lado fica inteira)
                rest = crop_clean(y0, fy - 4) if fy - 4 > y0 else None
                if rest is not None: parts.append(rest)
            else:
                tp = crop_clean(y0, fy - 4) if fy - 4 > y0 else None
                if tp is not None: parts.append(tp)
            if fig is not None:
                parts.append(fig)
        else:
            if spi == pi:
                PGx = page(spi).copy(); ln = d["line"]
                lw = ln["w"][0]
                PGx[max(0, lw[2] - 5): lw[4] + 2, max(0, ln["x0"] - 6): int(d["lx1"]) + 6] = 255
                sub = PGx[int(y0):int(y1), int(PLEFT[spi] - 40): W - 12]
                m_ = ink(sub)
                if m_.any():
                    yy = np.where(m_.any(axis=1))[0]; xx = np.where(m_.any(axis=0))[0]
                    parts.append(sub[yy[0]: yy[-1] + 1, xx[0]: xx[-1] + 1])
            else:
                r = crop_region(spi, y0, y1)
                if r is not None: parts.append(r)
    st_img = stack(parts)
    st = ""
    if st_img is not None:
        p, mm = save(pad(st_img), f"q{n:02d}")
        st = f"[[img:{p}|{min(mm, 180)}]]"
    tx = text_in(qsegs)
    tx = re.sub(r"^\S*\s*\d+\.\s*", "", tx)
    questions.append({"n": n, "subj": subject, "st": st, "op": ops, "ctx": ctx, "tx": tx})

    if gsegs:
        group_from(gsegs, subject, n + 1)

json.dump({"questions": questions, "groups": groups, "problems": problems}, open(f"{OUT}/{Y}.json", "w"), ensure_ascii=False, indent=0)
print(Y, len(questions), "questões", len(groups), "grupos", "problemas:", problems)
