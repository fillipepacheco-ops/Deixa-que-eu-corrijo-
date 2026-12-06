"""Empacota o IME (vestibular, prova objetiva da 1ª fase) para o app:
  src/data/banco/ime.json         questões (formato do banco + src "ime", tx = texto para busca)
  public/banco/ime/ANO/*.png      recortes fiéis da prova (enunciado e alternativas A–E)

ANO = ano do vestibular (2026 = vestibular 2025/2026, prova de outubro de 2025).
Fluxo: extract.py ANO (2019…2026) → este script. Classificação: classify.txt (códigos n do
taxonomy.py do ENEM e x de taxonomia_extra.json). Gabaritos oficiais: gabaritos.json."""
import json, os, re, sys
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, "/home/claude/enem")
sys.path.insert(0, os.path.join(HERE, "..", "banco-ita"))
from taxonomy import T  # noqa: E402
from fixtext import fix  # noqa: E402

REPO = os.path.abspath(os.path.join(HERE, "..", ".."))
OUT = "/tmp/ime/out"
DATA = os.path.join(REPO, "src/data/banco")
PUB = os.path.join(REPO, "public/banco/ime")
YEARS = range(2019, 2027)

IDX_N = [(d, t, s) for d, tops in T.items() for t, subs in tops.items() for s in subs]
IDX_X = {k: tuple(v) for k, v in json.load(open(os.path.join(HERE, "taxonomia_extra.json")))["codes"].items()}
GAB = {int(y): {int(n): a for n, a in d.items()} for y, d in json.load(open(os.path.join(HERE, "gabaritos.json"))).items()}


def tag(code):
    return list(IDX_X[code]) if code[0] == "x" else list(IDX_N[int(code[1:]) - 1])


manual = {}
for line in open(os.path.join(HERE, "classify.txt")):
    p = line.split()
    if p:
        for tok in p[1:]:
            n, codes = tok.split(":")
            manual[(int(p[0]), int(n))] = codes.split(",")


def subj(n):
    return "Matemática" if n <= 15 else "Física" if n <= 30 else "Química"


AREA = {"Matemática": "Matemática e suas Tecnologias", "Física": "Ciências da Natureza", "Química": "Ciências da Natureza"}

saved = set()


def save_img(src):
    m = re.match(r"/banco/ime/(\d+)/(.+)$", src)
    y, fn = m.group(1), m.group(2)
    os.makedirs(os.path.join(PUB, y), exist_ok=True)
    dst = os.path.join(PUB, y, fn)
    if dst in saved:
        return
    saved.add(dst)
    im = Image.open(os.path.join(OUT, "img", y, fn)).convert("L").point(lambda v: 255 if v > 228 else v)
    im.quantize(colors=16, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE).save(dst, optimize=True)


def imgs(s):
    for m in re.finditer(r"\[\[img:([^|\]]+)", s):
        save_img(m.group(1))


out = []
os.makedirs(PUB, exist_ok=True)
for y in YEARS:
    d = json.load(open(os.path.join(OUT, f"{y}.json")))
    for q in d["questions"]:
        n = q["n"]
        s = subj(n)
        codes = manual[(y, n)]
        tags = [tag(c) for c in codes]
        tags = [t for t in tags if t[0] == s] + [t for t in tags if t[0] != s]
        imgs(q["st"])
        [imgs(o) for o in q["op"]]
        a = GAB[y][n]
        ans = None if a == "X" else a
        out.append({"id": f"ime-{y}-{n:02d}", "src": "ime", "y": y, "n": n, "area": AREA[s], "d": s, "tags": tags,
                    "st": q["st"], "op": q["op"], "ans": ans, "nul": ans is None, "tx": fix(q["tx"])[:1500]})

json.dump(out, open(os.path.join(DATA, "ime.json"), "w"), ensure_ascii=False, separators=(",", ":"))

tax = json.load(open(os.path.join(DATA, "taxonomia.json")))
for d, t, s in IDX_X.values():
    disc = next((x for x in tax if x["d"] == d), None)
    if disc is None:
        disc = {"d": d, "topics": []}
        tax.append(disc)
    top = next((x for x in disc["topics"] if x["t"] == t), None)
    if top is None:
        top = {"t": t, "subs": []}
        disc["topics"].append(top)
    if s not in top["subs"]:
        top["subs"].append(s)
json.dump(tax, open(os.path.join(DATA, "taxonomia.json"), "w"), ensure_ascii=False, indent=1)
size = sum(os.path.getsize(os.path.join(dp, f)) for dp, _, fs in os.walk(PUB) for f in fs)
print(len(out), "questões;", sum(1 for q in out if q["nul"]), "anuladas;", size // 1024, "KB de figuras")
