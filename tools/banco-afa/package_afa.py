"""Empacota a AFA (EA CFOAV/CFOINT/CFOINF, provas objetivas, versão A) para o app:
  src/data/banco/afa.json         questões (formato do banco + src "afa", tx = texto para busca)
  src/data/banco/afa_textos.json  textos-base / constantes da Física {id: "[[img:...]]"}
  public/banco/afa/ANO/*.png      recortes fiéis da prova (enunciado, alternativas A–D, textos)

ANO = ano do exame (EA 2025 = prova aplicada em 2024). A redação não entra.
Fluxo: extract.py ANO (2018, 2019, 2021 … 2025) → este script.
Classificação: classify.txt (códigos n/h do taxonomy.py do ENEM e x de ../banco-ita/taxonomia_extra.json);
inglês é automático. Gabaritos oficiais (versão A): gabaritos.json (X = anulada)."""
import json, os, re, sys
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, "/home/claude/enem")
sys.path.insert(0, os.path.join(HERE, "..", "banco-ita"))
from taxonomy import T, T1  # noqa: E402
from fixtext import fix  # noqa: E402

REPO = os.path.abspath(os.path.join(HERE, "..", ".."))
OUT = "/tmp/afa/out"
DATA = os.path.join(REPO, "src/data/banco")
PUB = os.path.join(REPO, "public/banco/afa")
YEARS = [2018, 2019, 2021, 2022, 2023, 2024, 2025]
# ordem das disciplinas no caderno (blocos de 16): Português, Matemática, Inglês, Física
ORDER = {2018: "PMIF", 2019: "PMIF", 2021: "IFPM", 2022: "IFPM", 2023: "IFPM", 2024: "PMIF", 2025: "PMIF"}

IDX_H = [(d, t, s) for d, tops in T1.items() for t, subs in tops.items() for s in subs]
IDX_N = [(d, t, s) for d, tops in T.items() for t, subs in tops.items() for s in subs]
IDX_X = {k: tuple(v) for k, v in json.load(open(os.path.join(HERE, "..", "banco-ita", "taxonomia_extra.json")))["codes"].items()}
GAB = {int(y): {int(n): a for n, a in d.items()} for y, d in json.load(open(os.path.join(HERE, "gabaritos.json"))).items()}
LC = "Linguagens, Códigos e suas Tecnologias"


def tag(code):
    if code[0] == "x":
        return list(IDX_X[code])
    return list((IDX_H if code[0] == "h" else IDX_N)[int(code[1:]) - 1])


manual = {}
for line in open(os.path.join(HERE, "classify.txt")):
    p = line.split()
    if p:
        for tok in p[1:]:
            n, codes = tok.split(":")
            manual[(int(p[0]), int(n))] = codes.split(",")


def subj(y, n):
    return ORDER[y][(n - 1) // 16]


saved = set()


def save_img(src):
    m = re.match(r"/banco/afa/(\d+)/(.+)$", src)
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


def numeral(title):
    m = re.search(r"\b([IVX]+)$", title or "")
    return m.group(1) if m else ""


out, textos = [], {}
os.makedirs(PUB, exist_ok=True)
for y in YEARS:
    d = json.load(open(os.path.join(OUT, f"{y}.json")))
    groups = d["groups"]
    gsub = {}
    for g in groups:
        members = [q["n"] for q in d["questions"] if q["ctx"] == g["id"]]
        gsub[g["id"]] = subj(y, members[0]) if members else None
    prev = None
    for g in groups:  # texto sem questão própria (só citado): mesma disciplina do anterior
        if gsub[g["id"]] is None:
            gsub[g["id"]] = prev
        prev = gsub[g["id"]]
    gst = {g["id"]: g["st"] for g in groups}
    order = [g["id"] for g in groups]
    used = set()
    for q in d["questions"]:
        n = q["n"]
        s = subj(y, n)
        tx = fix(q["tx"])
        tx = re.sub(r"^[\d\s]{0,12}?\d\s?\d\s?[-–]\s+", "", tx)
        if s == "I":
            stem = tx.lower()
            vocab = re.search(r"substitu|underlined|highlighted|bold|word|express|phrase|meaning|means|refers to|stands for|synonym|closest|verb|tense|pronoun", stem[:220])
            tags = [list(IDX_H[(57 if vocab else 56) - 1])]
            disc, area = "Língua Inglesa", LC
        else:
            codes = manual.get((y, n))
            assert codes, (y, n)
            tags = [tag(c) for c in codes]
            if s == "P":
                disc, area = tags[0][0], LC
            else:
                disc = "Matemática" if s == "M" else "Física"
                area = "Matemática e suas Tecnologias" if s == "M" else "Ciências da Natureza"
                tags = [t for t in tags if t[0] == disc] + [t for t in tags if t[0] != disc]
        # texto-base: os citados no enunciado ("texto II", "Text I and Text II"), senão o mais recente
        ctx = q["ctx"] if q["ctx"] and gsub.get(q["ctx"]) == s else None
        refs = []
        for m in re.finditer(r"\b[Tt][Ee][Xx][Tt][Oo]?[Ss]?\s+((?:[IVX]+)(?:\s*(?:,|\be\b|\band\b)\s*(?:[Tt]ext[o]?\s+)?[IVX]+\b)*)", tx):
            refs += re.findall(r"[IVX]+", m.group(1))
        if s in "PI" and refs:
            hit = []
            for r in refs:
                for g in groups:
                    if gsub[g["id"]] == s and numeral(g["title"]) == r and g["id"] not in hit:
                        hit.append(g["id"])
            if hit:
                hit.sort(key=order.index)
                ctx = "+".join(hit) if len(hit) > 1 else hit[0]
                if len(hit) > 1:
                    gst[ctx] = "\n".join(gst[h] for h in hit)
        imgs(q["st"])
        [imgs(o) for o in q["op"]]
        a = GAB[y][n]
        ans = None if a == "X" else a
        item = {"id": f"afa-{y}-{n:02d}", "src": "afa", "y": y, "n": n, "area": area, "d": disc, "tags": tags,
                "st": q["st"], "op": q["op"], "ans": ans, "nul": ans is None, "tx": tx[:1500]}
        if ctx:
            item["ctx"] = ctx
            used.add(ctx)
        out.append(item)
    for gid in used:
        imgs(gst[gid])
        textos[gid] = gst[gid]

json.dump(out, open(os.path.join(DATA, "afa.json"), "w"), ensure_ascii=False, separators=(",", ":"))
json.dump(textos, open(os.path.join(DATA, "afa_textos.json"), "w"), ensure_ascii=False, separators=(",", ":"))
size = sum(os.path.getsize(os.path.join(dp, f)) for dp, _, fs in os.walk(PUB) for f in fs)
print(len(out), "questões;", sum(1 for q in out if q["nul"]), "anuladas;", len(textos), "textos;", size // 1024, "KB de figuras")
