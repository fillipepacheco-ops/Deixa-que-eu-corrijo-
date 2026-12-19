"""Acrescenta a prova do PAS 1 de 2026 ao banco (sem refazer os outros anos).

    python3 pas_extract.py 2026 PROVA.pdf out
    pdftotext -layout GABARITO.pdf gab2026.txt
    python3 add_2026.py out gab2026.txt

Gabarito: oficial PRELIMINAR (aplicação em 06/12/2026). Quando sair o definitivo, rode de
novo com o PDF novo: as entradas de 2026 são substituídas (X = anulado).
Só a Parte II (itens 11 a 100); a língua estrangeira fica de fora, como nos outros anos.
"""
import json
import os
import re
import sys

from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))
OUT, GABTXT = sys.argv[1], sys.argv[2]
Y = 2026
ns = {}
exec(open(os.path.join(REPO, "tools/banco-enem/taxonomy.py")).read(), ns)
AREA, T, T1 = ns["AREA"], ns["T"], ns["T1"]
IDX_H = [(d, t, s) for d, tops in T1.items() for t, subs in tops.items() for s in subs]
IDX_N = [(d, t, s) for d, tops in T.items() for t, subs in tops.items() for s in subs]
LC, CH = "Linguagens, Códigos e suas Tecnologias", "Ciências Humanas e suas Tecnologias"
AREA1 = {d: (CH if d in ("História", "Geografia", "Filosofia", "Sociologia") else LC) for d in T1}


def tag(code):
    if code == "CONJ":  # subtópico que veio com as provas do ITA/IME (taxonomia_extra)
        return ["Matemática", "Conjuntos, lógica e números", "Conjuntos e operações"]
    return list((IDX_H if code[0] == "h" else IDX_N)[int(code[1:]) - 1])


# ---------------------------------------------------------------- gabarito (linhas Item / Gabarito)
gab, nums = {}, None
for line in open(GABTXT):
    line = line.replace("Tipo D", "TIPOD")
    toks = line.split()
    if "Gabarito" in toks and nums:
        vals = [t for t in toks if t != "Gabarito"]
        assert len(vals) == len(nums), (nums, vals)
        for n, v in zip(nums, vals):
            gab[str(n)] = v
        gab.pop("None", None)
        nums = None
    elif "Item" in toks:
        seq = [int(t) for t in toks if t.isdigit()]
        if len(seq) == 20:
            # nas linhas das línguas estrangeiras (1 a 10) os números ficam de fora
            nums = [n if n >= 11 else None for n in seq]
assert sorted(map(int, gab)) == list(range(11, 101)), sorted(map(int, gab))

manual, cur = {}, None
for line in open(os.path.join(HERE, "manual.txt")):
    line = line.strip()
    if re.fullmatch(r"\d{4}", line):
        cur = line
    elif cur == str(Y):
        for tok in line.split():
            n, codes = tok.split(":")
            manual[int(n)] = codes.split(",")

d = json.load(open(os.path.join(OUT, f"{Y}.json")))
G = {g["id"]: g["st"] for g in d["groups"]}
items = {i["n"]: i for i in d["items"] if not i["lang"] and i["n"] >= 11}

# ---------------------------------------------------------------- correções conferidas na prova impressa
R = r"17\sqrt{4 + 2\sqrt{2}}"
H = r"\frac{17}{2}\sqrt{4 + 2\sqrt{2}}"
K = r"−\frac{141}{289(8 + 4\sqrt{2})}"
items[37]["st"] = r"O valor do sen(22,5°) é \frac{\sqrt{2 − \sqrt{2}}}{2}."
rest, purcell = G[10].split("Considere, ainda,", 1)[1].split("\nHenry Purcell", 1)
items[38]["st"] += (
    f"\nE(x) = {K}(x + {H})(x − {R})\ne\nD(x) = {K}(x − {H})(x + {R}),\nem que −{H} ≤ x ≤ {H}.\nConsidere, ainda," + rest
)
G[10] = "Henry Purcell" + purcell


def sub(s, a, b):
    assert s.count(a) == 1, (a, s.count(a))
    return s.replace(a, b)


G[8] = sub(G[8], "3.600 m²", "3.600 m^{2}")
G[11] = sub(G[11], "fá –\nfá♯", "fá – fá♯")
G[11] = sub(G[11], "(ou si♭) – si\n", "(ou si♭) – si.\n")  # o ponto evita que a linha se junte à seguinte
G[11] = sub(G[11], "𝑛", "n")
G[25] = re.sub(r"por dia \([^/]*s/dia\)", "por dia (μs/dia)", G[25])
i0 = G[11].index("L = 10 ×")
i1 = G[11].index("W/m^{2}.", i0)
G[11] = G[11][:i0] + r"L = 10 × log_{10} \frac{I}{I_{0}}, em que I representa a intensidade sonora, medida em W/m^{2}, sendo I_{0} = 10^{−12} " + G[11][i1:]
G[13] = sub(sub(G[13], "aproveitandose", "aproveitando-se"), "convertendose", "convertendo-se")
items[25]["st"] = sub(items[25]["st"], "valerse", "valer-se")
G[22] = G[22].replace("\U0001d463\u20d7", "v")
tail76, g77 = G[21].split(" Em outubro de 2025", 1)
m = re.fullmatch(r"(testando”)\nB (.+)\nC (.+)\nD (.+)", tail76)
items[76]["op"] = {"A": items[76]["op"]["A"] + " " + m[1], "B": m[2], "C": m[3], "D": m[4]}
G[21] = "Em outubro de 2025" + g77

saved = {}


def clean(s):
    s = re.sub(r"\n{2,}", "\n", s.strip())
    s = re.sub(r" +\}", "} ", s)  # "I_{0 }=" → "I_{0} ="
    for src in re.findall(r"\[\[img:([^|\]]+)\|", s):
        fn = src.rsplit("/", 1)[1]
        dst = os.path.join(REPO, "public/banco/pas", str(Y), fn)
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        if fn not in saved:
            im = Image.open(os.path.join(OUT, "img", str(Y), fn)).convert("RGB")
            px = im.resize((max(1, im.width // 8), max(1, im.height // 8)))
            if all(abs(r - g) < 12 and abs(g - b) < 12 for r, g, b in px.getdata()):
                im.convert("L").save(dst, optimize=True)
            else:
                im.quantize(colors=128, method=Image.Quantize.MEDIANCUT).save(dst, optimize=True)
            saved[fn] = os.path.getsize(dst)
    return s


qs, texts = [], {}
for n in range(11, 101):
    it, a = items[n], gab[str(n)]
    if len(it["op"]) == 4:
        typ = "multiple_choice"
    elif a == "TIPOD":
        typ = "essay"
    elif a.isdigit():
        typ = "numeric"
    else:
        typ = "true_false"
    ok = {"multiple_choice": "ABCDX", "true_false": "CEX", "numeric": a, "essay": "TIPOD"}[typ]
    assert a in ok, (n, typ, a)
    tags = [tag(c) for c in manual[n]]
    disc = tags[0][0]
    gid = f"pas1-{Y}-t{it['g']:02d}"
    texts[gid] = clean(G[it["g"]])
    qs.append({
        "id": f"pas1-{Y}-{n:03d}", "src": "pas1", "y": Y, "n": n,
        "area": AREA.get(disc) or AREA1[disc], "d": disc, "tags": tags,
        "st": clean(it["st"]),
        "op": [clean(it["op"][l]) for l in "ABCD"] if typ == "multiple_choice" else [],
        "ans": None if a == "X" or typ == "essay" else a, "nul": a == "X", "type": typ, "ctx": gid,
    })

B = os.path.join(REPO, "src/data/banco")


def dump(path, obj):
    json.dump(obj, open(path, "w"), ensure_ascii=False, separators=(",", ":"))


old = json.load(open(f"{B}/pas1.json"))
dump(f"{B}/pas1.json", [q for q in old if q["y"] != Y] + qs)
oldt = json.load(open(f"{B}/pas1_textos.json"))
dump(f"{B}/pas1_textos.json", {**{k: v for k, v in oldt.items() if not k.startswith(f"pas1-{Y}-")}, **texts})
gp = os.path.join(HERE, "gabaritos.json")
allg = json.load(open(gp))
allg[str(Y)] = gab
json.dump(allg, open(gp, "w"), ensure_ascii=False, indent=1)
print(len(qs), "itens;", len(texts), "textos-base;", len(saved), "figuras", sum(saved.values()) // 1024, "KB")
