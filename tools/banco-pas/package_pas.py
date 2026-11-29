"""Empacota o PAS 1 para o app:
  src/data/banco/pas1.json        itens (mesmo formato do ENEM + type/ctx/src)
  src/data/banco/pas1_textos.json textos-base {id: texto}
  public/banco/pas/ANO/*.png      figuras
Só a Parte II (itens 11 a 100); a língua estrangeira fica de fora."""
import json
import os
import re
import sys

from PIL import Image

sys.path.insert(0, "/home/claude/enem")
from taxonomy import AREA, T, T1  # noqa: E402

REPO = "/home/claude/deixa-que-eu-corrijo-"
IDX_H = [(d, t, s) for d, tops in T1.items() for t, subs in tops.items() for s in subs]
IDX_N = [(d, t, s) for d, tops in T.items() for t, subs in tops.items() for s in subs]
gab = json.load(open("gabaritos.json"))
LC, CH = "Linguagens, Códigos e suas Tecnologias", "Ciências Humanas e suas Tecnologias"
AREA1 = {d: (CH if d in ("História", "Geografia", "Filosofia", "Sociologia") else LC) for d in T1}

manual, cur = {}, None
for line in open("manual.txt"):
    line = line.strip()
    if re.fullmatch(r"\d{4}", line):
        cur = line
        continue
    for tok in line.split():
        n, codes = tok.split(":")
        manual[(cur, n)] = codes.split(",")


def tag(code):
    return list((IDX_H if code[0] == "h" else IDX_N)[int(code[1:]) - 1])


saved = set()


def save_img(src):
    """/banco/pas/ANO/arq.png: copia para public/ (cinza vira L, cor vira paleta)."""
    m = re.match(r"/banco/pas/(\d+)/(.+)$", src)
    y, fn = m.group(1), m.group(2)
    dst_dir = os.path.join(REPO, "public/banco/pas", y)
    os.makedirs(dst_dir, exist_ok=True)
    dst = os.path.join(dst_dir, fn)
    if dst in saved:
        return
    saved.add(dst)
    im = Image.open(os.path.join("out/img", y, fn)).convert("RGB")
    px = im.resize((max(1, im.width // 8), max(1, im.height // 8)))
    gray = all(abs(r - g) < 12 and abs(g - b) < 12 for r, g, b in px.getdata())
    if gray:
        im.convert("L").save(dst, optimize=True)
    else:
        im.quantize(colors=128, method=Image.Quantize.MEDIANCUT).save(dst, optimize=True)


def clean(s, y):
    s = s.strip()
    if y == 2017:  # decodificação: "(" virou "’", "ℓ" virou "R", sobra de cabeçalho
        s = re.sub(r"’(?=[^()’]{0,40}\))", "(", s)
        s = re.sub(r"\(R\. ?(\d)", r"(ℓ. \1", s)
        s = s.replace("Q@RBTMGN", "")
        # razão áurea (itens 49 e 50): a fração (1 + √5)/2 volta para dentro da frase
        s = re.sub(r"do\nmaior deles pelo menor for igual a \. Presente em diversas\n(\[\[img:[^\]]+\]\])\n", r"do maior deles pelo menor for igual a \1. Presente em diversas ", s)
    s = re.sub(r"^Sucata Página: \d+\s*", "", s, flags=re.M)
    s = re.sub(r"\n{2,}", "\n", s).strip()
    for src in re.findall(r"\[\[img:([^|\]]+)\|", s):
        save_img(src)
    return s


questions = []
texts = {}
stats = {}
for y in range(2015, 2026):
    d = json.load(open(f"out/{y}.json"))
    G = {g["id"]: g for g in d["groups"]}
    items = [i for i in d["items"] if not i["lang"]]
    gy = gab.get(str(y), {})
    order = [g["id"] for g in d["groups"]]
    # textos-base: um comando curto que só retoma um texto anterior herda esse texto
    ctx_text = {}
    for k, gid in enumerate(order):
        st = clean(G[gid]["st"], y)
        if st and len(st) < 450 and "[[img:" not in st and re.search(r"\b(texto|obra|trecho|fragmento)", st, re.I):
            prev = []
            for back in order[max(0, k - 3):k][::-1]:
                ptxt = clean(G[back]["st"], y)
                words = re.findall(r"[A-ZÁÉÍÓÚÂÊÔÃÕ][\wÀ-ú]+(?: [a-zà-ú]{1,3})?(?: [A-ZÁÉÍÓÚÂÊÔÃÕ\d][\wÀ-ú]*)+", st)
                if any(w in ptxt for w in words if len(w) >= 8):
                    prev.insert(0, re.sub(r"\n[^\n]*(julgue|assinale|faça o que se pede)[^\n]*$", "", ptxt, flags=re.I))
            if prev:
                st = "\n".join(prev + [st])
        ctx_text[gid] = st
    for gid in order:
        if ctx_text[gid]:
            gi = [i["n"] for i in items if i["g"] == gid]
            if gi:
                texts[f"pas1-{y}-t{gid:02d}"] = ctx_text[gid]
    if y == 2017 and not any(i["n"] == 50 for i in items):
        # item 50 de 2017: o número dele não sai do PDF embaralhado; texto conferido na prova
        k = next(k for k, i in enumerate(items) if i["n"] == 49)
        items.insert(k + 1, {"n": 50, "lang": None, "g": items[k]["g"], "op": {},
                             "st": "Se dois números estão em razão áurea e cada um deles for dividido por um mesmo número diferente de zero, os números resultantes também estarão em razão áurea."})
    nums = {i["n"] for i in items}
    for it in items:
        n = it["n"]

        a = gy.get(str(n))
        nop = len(it["op"])
        if nop >= 3:
            typ = "multiple_choice"
        elif a and re.fullmatch(r"\d{1,3}", a):
            typ = "numeric"
        elif a in ("TIPOD",) or (a == "D" and nop == 0) or (a is None and re.search(r"\b(redija|descreva|explique|desenhe|esboce|represente|escreva|comente)\b", it["st"], re.I) and nop == 0):
            typ = "essay"
        else:
            typ = "true_false"
        if typ == "multiple_choice":
            ans = a if a in ("A", "B", "C", "D") else None
        elif typ == "numeric":
            ans = str(int(a)) if a and a.isdigit() else None
        elif typ == "true_false":
            ans = a if a in ("C", "E") else None
        else:
            ans = None
        codes = manual.get((str(y), str(n)), [])
        tags = [tag(c) for c in codes]
        disc = tags[0][0] if tags else "Interdisciplinar"
        area = AREA.get(disc) or AREA1.get(disc, "Interdisciplinar")
        gid = it["g"]
        q = {
            "id": f"pas1-{y}-{n:03d}",
            "src": "pas1",
            "y": y,
            "n": n,
            "area": area,
            "d": disc,
            "tags": tags,
            "st": clean(it["st"], y),
            "op": [clean(it["op"].get(l, ""), y) for l in "ABCD"] if typ == "multiple_choice" else [],
            "ans": ans,
            "nul": a == "X",
            "type": typ,
        }
        if ctx_text.get(gid):
            q["ctx"] = f"pas1-{y}-t{gid:02d}"
        questions.append(q)
        stats.setdefault(y, {}).setdefault(typ, 0)
        stats[y][typ] += 1

json.dump(questions, open(os.path.join(REPO, "src/data/banco/pas1.json"), "w"), ensure_ascii=False, separators=(",", ":"))
json.dump(texts, open(os.path.join(REPO, "src/data/banco/pas1_textos.json"), "w"), ensure_ascii=False, separators=(",", ":"))
print(len(questions), "itens;", len(texts), "textos-base")
for y, s in stats.items():
    print(y, s)
print("sem gabarito:", sum(1 for q in questions if q["ans"] is None and not q["nul"] and q["type"] != "essay"))
