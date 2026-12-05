"""Empacota o ITA (vestibular, 1ª fase) para o app:
  src/data/banco/ita.json         questões (formato do banco + src "ita", tx = texto para busca)
  src/data/banco/ita_textos.json  textos-base / constantes {id: "[[img:...]]"}
  public/banco/ita/ANO/*.png      recortes fiéis da prova (enunciado, alternativas A–E, textos)
  src/data/banco/taxonomia.json   + tópicos que o ITA precisa (taxonomia_extra.json)

Fluxo: render.py (páginas 200 dpi) → OCR das páginas sem texto (tesseract por) → words.py →
extract.py ANO → este script. Classificação: math.txt, phys.txt, chem.txt, port.txt (códigos n/h do
taxonomy.py do ENEM e x deste diretório); inglês é automático."""
import json, os, re, subprocess, sys
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, "/home/claude/enem")
from taxonomy import T, T1  # noqa: E402
from fixtext import fix  # noqa: E402

REPO = os.path.abspath(os.path.join(HERE, "..", ".."))
OUT = "/tmp/ita/out"
DATA = os.path.join(REPO, "src/data/banco")
PUB = os.path.join(REPO, "public/banco/ita")
YEARS = [2019, 2020, 2021, 2022, 2023, 2024, 2025, 2026]
GAB = {2019: "768a1a59", 2020: "17b5c162", 2021: "3aea5cca", 2022: "f088e19a", 2023: "90f86d2c", 2024: "78f958c7", 2025: "0561ab1f", 2026: "8b35681c"}

IDX_H = [(d, t, s) for d, tops in T1.items() for t, subs in tops.items() for s in subs]
IDX_N = [(d, t, s) for d, tops in T.items() for t, subs in tops.items() for s in subs]
EXTRA = json.load(open(os.path.join(HERE, "taxonomia_extra.json")))
IDX_X = {k: tuple(v) for k, v in EXTRA["codes"].items()}

def tag(code):
    if code[0] == "x":
        return list(IDX_X[code])
    return list((IDX_H if code[0] == "h" else IDX_N)[int(code[1:]) - 1])

manual = {}
for f in ("math.txt", "phys.txt", "chem.txt", "port.txt"):
    for line in open(os.path.join(HERE, f)):
        p = line.split()
        if not p: continue
        y = int(p[0])
        for tok in p[1:]:
            n, codes = tok.split(":")
            manual[(y, int(n))] = codes.split(",")

def subject_ranges(y):
    if y >= 2025:
        return [(1, 12, "Matemática"), (13, 24, "Física"), (25, 36, "Química"), (37, 48, "Inglês")]
    if y in (2020, 2021, 2022):
        return [(1, 15, "Física"), (16, 30, "Português"), (31, 40, "Inglês"), (41, 55, "Matemática"), (56, 70, "Química")]
    return [(1, 12, "Física"), (13, 24, "Português"), (25, 36, "Inglês"), (37, 48, "Matemática"), (49, 60, "Química")]

def subj(y, n):
    return next(s for a, b, s in subject_ranges(y) if a <= n <= b)

def gabarito(y):
    pdf = [f for f in os.listdir("/mnt/user-data/uploads") if f.startswith(GAB[y])][0]
    t = subprocess.run(["pdftotext", "-layout", "/mnt/user-data/uploads/" + pdf, "-"], capture_output=True, text=True).stdout
    g = {}
    for n, a in re.findall(r"(?<!\d)(\d{1,2})\s+(\(\*{1,2}\)|[A-E])(?![A-Za-z])", t):
        g[int(n)] = None if "*" in a else a
    return g

LC = "Linguagens, Códigos e suas Tecnologias"
AREA = {"Matemática": "Matemática e suas Tecnologias", "Física": "Ciências da Natureza", "Química": "Ciências da Natureza"}

saved = set()
def save_img(src):
    m = re.match(r"/banco/ita/(\d+)/(.+)$", src)
    y, fn = m.group(1), m.group(2)
    os.makedirs(os.path.join(PUB, y), exist_ok=True)
    dst = os.path.join(PUB, y, fn)
    if dst in saved: return
    saved.add(dst)
    im = Image.open(os.path.join(OUT, "img", y, fn)).convert("L").point(lambda v: 255 if v > 228 else v)
    im.quantize(colors=16, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE).save(dst, optimize=True)

def imgs(s):
    for m in re.finditer(r"\[\[img:([^|\]]+)", s):
        save_img(m.group(1))

out, textos = [], {}
os.makedirs(PUB, exist_ok=True)
for y in YEARS:
    d = json.load(open(os.path.join(OUT, f"{y}.json")))
    g = gabarito(y)
    used_ctx = set()
    for q in d["questions"]:
        n = q["n"]
        s = subj(y, n)
        if s == "Inglês":
            stem = fix(q["tx"]).lower()
            vocab = re.search(r"substitu|sublinhad|palavra|express|termo|significad|sinônim|refere-se|meaning|word", stem[:220])
            tags = [list(IDX_H[(57 if vocab else 56) - 1])]
            disc, area = "Língua Inglesa", LC
        else:
            codes = manual.get((y, n))
            assert codes, (y, n, s)
            tags = [tag(c) for c in codes]
            if s == "Português":
                disc, area = tags[0][0], LC
            else:
                disc, area = s, AREA[s]
                tags = [t for t in tags if t[0] == s] + [t for t in tags if t[0] != s]
        imgs(q["st"]); [imgs(o) for o in q["op"]]
        ans = g.get(n, "?")
        assert ans != "?", (y, n)
        item = {"id": f"ita-{y}-{n:02d}", "src": "ita", "y": y, "n": n, "area": area, "d": disc, "tags": tags,
                "st": q["st"], "op": q["op"], "ans": ans, "nul": ans is None, "tx": fix(q["tx"])[:1500]}
        if q["ctx"]:
            item["ctx"] = q["ctx"]; used_ctx.add(q["ctx"])
        out.append(item)
    for grp in d["groups"]:
        if grp["id"] in used_ctx:
            imgs(grp["st"]); textos[grp["id"]] = grp["st"]

json.dump(out, open(os.path.join(DATA, "ita.json"), "w"), ensure_ascii=False, separators=(",", ":"))
json.dump(textos, open(os.path.join(DATA, "ita_textos.json"), "w"), ensure_ascii=False, separators=(",", ":"))

# taxonomia: acrescenta os tópicos do ITA (sem mexer no que já existe)
tax = json.load(open(os.path.join(DATA, "taxonomia.json")))
for d, t, s in IDX_X.values():
    disc = next((x for x in tax if x["d"] == d), None)
    if disc is None:
        disc = {"d": d, "topics": []}; tax.append(disc)
    top = next((x for x in disc["topics"] if x["t"] == t), None)
    if top is None:
        top = {"t": t, "subs": []}; disc["topics"].append(top)
    if s not in top["subs"]:
        top["subs"].append(s)
json.dump(tax, open(os.path.join(DATA, "taxonomia.json"), "w"), ensure_ascii=False, indent=1)
size = sum(os.path.getsize(os.path.join(dp, f)) for dp, _, fs in os.walk(PUB) for f in fs)
print(len(out), "questões;", sum(1 for q in out if q["nul"]), "anuladas;", len(textos), "textos;", size // 1024, "KB de figuras")
