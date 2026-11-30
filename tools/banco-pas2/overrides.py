"""Itens do PAS 2 em que a matemática/química (fontes Cambria Math, Symbol) não sai como texto:
o enunciado (ou a alternativa) vira recorte da prova.  B = (página, x0, topo, x1, base) em pontos."""
import os
from PIL import Image
import numpy as np

PDF = {2021: "0370814e-2021.pdf", 2022: "e4692c27-2022.pdf", 2023: "eedd6e59-2023.pdf"}
DPI = 200

ITEMS = {
    2021: {
        55: {"op": [(4, 58, 355, 297, 368), (4, 58, 368, 297, 380), (4, 58, 380, 297, 393), (4, 58, 392, 297, 405)]},
        58: {"st": [(4, 44, 744, 297, 812)]},
        59: {"st": [(4, 319, 46, 572, 100)]},
        60: {"st": [(4, 319, 98, 572, 124)], "op": [(4, 333, 123, 572, 138), (4, 333, 137, 572, 152), (4, 333, 151, 572, 165), (4, 333, 164, 572, 179)]},
        61: {"st": [(4, 319, 438, 572, 499)], "op": [(4, 333, 499, 572, 514), (4, 333, 514, 572, 529), (4, 333, 529, 572, 544), (4, 333, 544, 572, 559)]},
        94: {"st": [(8, 44, 185, 297, 229)]},
        95: {"st": [(8, 44, 231, 297, 289)]},
        96: {"st": [(8, 44, 291, 297, 439)]},
        98: {"st": [(8, 319, 128, 572, 156)]},
        100: {"st": [(8, 319, 229, 572, 275)]},
        110: {"op": [(9, 326, 472, 520, 556), (9, 326, 557, 520, 640), (9, 326, 641, 520, 723), (9, 326, 724, 520, 808)]},
    },
    2022: {
        93: {"st": [(11, 319, 196, 572, 262)], "op": [(11, 335, 265, 572, 309), (11, 335, 312, 572, 356), (11, 335, 359, 572, 403), (11, 335, 406, 572, 450)]},
        94: {"st": ["Na formação inicial dessa comunidade, a quantidade de indígenas era inferior à quantidade de africanos."]},
    },
    2023: {
        42: {"st": [(7, 319, 112, 572, 159), "KEEPIMG"]},
        61: {"st": [(9, 319, 617, 572, 701)]},
    },
}
# textos-base: (ano, primeiro item do texto) -> recorte; "" = sem texto-base
GROUPS = {
    (2021, 58): [(4, 26, 650, 297, 743)],
    (2021, 94): [(8, 26, 47, 297, 182)],
    (2021, 56): "",
}

_pages = {}


def page(y, pi):
    k = (y, pi)
    if k not in _pages:
        fn = f"/tmp/pas2_pages/{y}/p{pi:03d}.png"
        if not os.path.exists(fn):
            os.system(f"pdftoppm -f {pi + 1} -l {pi + 1} -r {DPI} -png /mnt/user-data/uploads/{PDF[y]} /tmp/ov_{y}_{pi}")
            fn = [f for f in os.listdir("/tmp") if f.startswith(f"ov_{y}_{pi}")][0]
            fn = "/tmp/" + fn
        _pages[k] = Image.open(fn).convert("RGB")
    return _pages[k]


def crop(y, box, name):
    pi, x0, t, x1, b = box
    im = page(y, pi)
    s = DPI / 72
    r = im.crop((int(x0 * s), int(t * s), int(x1 * s), int(b * s)))
    a = np.array(r.convert("L"))
    # tira lascas de linhas vizinhas cortadas na borda de cima/baixo
    rows = (a < 200).any(axis=1)
    runs, st = [], None
    for i, v in enumerate(list(rows) + [False]):
        if v and st is None:
            st = i
        elif not v and st is not None:
            runs.append((st, i)); st = None
    if len(runs) > 1 and runs[0][1] - runs[0][0] < 14 and runs[0][0] <= 4:
        a[: runs[1][0]] = 255
    if len(runs) > 1 and runs[-1][1] - runs[-1][0] < 14 and runs[-1][1] >= len(rows) - 5:
        a[runs[-2][1]:] = 255
    ys, xs = np.where(a < 235)
    if len(xs):
        r = r.crop((max(0, xs.min() - 6), max(0, ys.min() - 6), min(a.shape[1], xs.max() + 7), min(a.shape[0], ys.max() + 7)))
    d = f"out/img/{y}"
    r.save(os.path.join(d, name + ".png"))
    wmm = round(r.size[0] / s * 25.4 / 72, 1)
    return f"[[img:/banco/pas/{y}/{name}.png|{wmm}]]"


def build(segs, y, name, keep=""):
    out = []
    for k, sg in enumerate(segs):
        if sg == "KEEPIMG":
            out.append(keep)
        elif isinstance(sg, str):
            out.append(sg)
        else:
            out.append(crop(y, sg, f"{name}-{k + 1}"))
    return "\n".join(out)
