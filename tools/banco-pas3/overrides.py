"""Itens do PAS 2 em que a matemática/química (fontes Cambria Math, Symbol) não sai como texto:
o enunciado (ou a alternativa) vira recorte da prova.  B = (página, x0, topo, x1, base) em pontos."""
import os
from PIL import Image
import numpy as np

PDF = {2018: "288f7a2b-407_PAS3_001_03.pdf", 2019: "0fa90382-463_PAS_3_2019_Matriz.pdf", 2020: "55886aa2-2020.pdf", 2021: "ff89dd94-2021.pdf",
       2022: "8991e280-2022.pdf", 2023: "4fbe66c7-2023.pdf", 2024: "435e3c5b-2024.pdf", 2025: "c770c3b6-2025.pdf"}
DPI = 200

ITEMS = {
    2018: {
        15: {"op": ["resignação e humildade.", "ressignificação e transformação.", "resiliência e frialdade.", "repugnância e moralidade."]},
        33: {"op": [(7, 336, 133, 426, 202), (7, 336, 202, 426, 270), (7, 336, 270, 426, 338), (7, 336, 337, 426, 407)]},
        111: {"st": ["Sabendo que a proteção de superfícies metálicas contra a corrosão pode ser feita por deposição de uma camada polimérica, "
                     "assinale a opção que apresenta dois monômeros adequados para a síntese de um polímero de poliamida empregados com a finalidade de recobrimento."],
              "op": [(15, 58, 622, 292, 664), (15, 58, 664, 292, 704), (15, 58, 708, 292, 750), (15, 58, 758, 292, 798)]},
    },
    2019: {
        93: {"op": ["(3√3)/2 m e 9√3 m^{2}.", "3√3 m e (9√3)/2 m^{2}.", "√3 m e 6√3 m^{2}.", "2√3 m e 12√3 m^{2}."]},
        108: {"op": [(13, 64, 661, 151, 731), (13, 64, 726, 151, 797), (13, 186, 661, 273, 731), (13, 186, 726, 273, 797)]},
    },
    2020: {
        97: {"st": ["Sendo i a unidade imaginária, o ponto z_{5} é igual a"],
             "op": ["(3/2)(1 + i√3).", "(3/2)(−1 + i√3).", "(3/2)(1 − i√3).", "(3/2)(−1 − i√3)."]},
    },
    2021: {
        31: {"op": ["a + b = 2√3 + 2", "a + b = 2√3 + 3", "a + b = 3√3 + 2", "a + b = 3√3 + 3"]},
        83: {"op": [(8, 59, 396, 175, 497), (8, 59, 499, 175, 600), (8, 59, 602, 175, 704), (8, 59, 706, 175, 807)]},
        120: {"op": [(13, 59, 615, 107, 634), (13, 59, 634, 160, 682), (13, 59, 683, 110, 743), (13, 59, 743, 107, 812)]},
    },
    2022: {
        71: {"st": ["Assinale a opção que associa correta e completamente os grupos hidroxila (—OH) e carbonila (>C=O) do ácido carmínico "
                    "às respectivas funções orgânicas das quais eles fazem parte."],
             "op": ["—OH: fenol e ácido carboxílico; >C=O: éter e ácido carboxílico.",
                    "—OH: álcool e aldeído; >C=O: éster e aldeído.",
                    "—OH: álcool, fenol e ácido carboxílico; >C=O: cetona e ácido carboxílico.",
                    "—OH: éter e amida; >C=O: cetona e amida."]},
    },
    2023: {
        81: {"op": ["si♭.", "dó.", "fá.", "sol."]},
    },
    2024: {
        120: {"op": ["não haverá corrente elétrica em nenhum momento, já que não existe bateria no circuito da bobina.",
                     "surgirá uma corrente induzida na bobina que cria um campo magnético induzido que tende a diminuir o campo magnético do ímã.",
                     "surgirá uma corrente induzida na bobina que cria um campo magnético induzido que tende a aumentar o campo magnético do ímã.",
                     "surgirá uma corrente induzida na bobina que será sempre no mesmo sentido, independentemente de o imã se aproximar ou se afastar da bobina."]},
    },
}
GROUPS = {}
# limpezas pontuais no texto-base (regex, troca)
GROUPFIX = {
    (2018, 11): [(r"^[\s\S]*?the two men have built the object in front of the museum\.\n", "")],
    (2018, 16): [(r"^D repugnância e moralidade\. Fiura\n", "Figura\n")],
    (2019, 109): [(r"^A C\n\[\[img:[^\]]+\]\]\n\[\[img:[^\]]+\]\]\nB D\n", "")],
}

_pages = {}


def page(y, pi):
    k = (y, pi)
    if k not in _pages:
        fn = f"/tmp/pas3_pages/{y}/p{pi:03d}.png"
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
    return f"[[img:/banco/pas3/{y}/{name}.png|{wmm}]]"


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
