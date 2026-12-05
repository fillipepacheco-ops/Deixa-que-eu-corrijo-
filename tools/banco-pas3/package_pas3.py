"""Empacota o PAS 3 para o app:
  src/data/banco/pas3.json        itens (mesmo formato do ENEM + type/ctx/src)
  src/data/banco/pas3_textos.json textos-base {id: texto}
  public/banco/pas3/ANO/*.png     figuras
Só a Parte 2 (itens 11 a 120); a língua estrangeira fica de fora."""
import json
import os
import re
import sys

from PIL import Image

sys.path.insert(0, "/home/claude/enem")
from taxonomy import AREA, T, T1  # noqa: E402
import overrides as OV  # noqa: E402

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
    m = re.match(r"/banco/pas3?/(\d+)/(.+)$", src)
    y, fn = m.group(1), m.group(2)
    dst_dir = os.path.join(REPO, "public/banco/pas3", y)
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


SYM = {0xF0B0: "°", 0xF0D7: "×", 0xF061: "α", 0xF062: "β", 0xF067: "γ", 0xF064: "δ", 0xF044: "Δ", 0xF0AE: "→", 0xF06D: "μ", 0xF0BE: "—",
       0xF06C: "λ", 0xF0B4: "×", 0xF02D: "−", 0xF066: "φ", 0xF071: "θ", 0xF070: "π", 0xF0A3: "≤", 0xF0B3: "≥", 0xF0B1: "±",
       0xF0BB: "≈", 0xF0A5: "∞", 0xF077: "ω", 0xF072: "ρ", 0xF073: "σ", 0xF074: "τ", 0xF057: "Ω", 0xF0B7: "•", 0xF0AC: "←", 0xF0AB: "↔"}


def clean(s, y):
    s = s.strip()
    s = "".join(SYM.get(ord(c), c) if 0xF000 <= ord(c) <= 0xF8FF else c for c in s)
    s = s.replace("\uf020", " ")
    s = re.sub(r"(?m)^\(cid:\d+\)\s*", "• ", s)
    s = re.sub(r"\(cid:\d+\)", "", s)
    if y == 2017:  # fonte das fontes/créditos: "(" saiu "!" e ")" saiu "("
        s = re.sub(r"!([^!()\n]{1,90})\(", r"(\1)", s)
    if y == 2017:
        s = re.sub(r"\(R\. ?(\d)", r"(ℓ. \1", s)
        s = s.replace("Q@RBTMGN", "")
    if y == 2016:  # na fonte de 2016, "$" é ≥ e "!" é o sinal de menos
        s = re.sub(r"(\w) \$ (\d)", r"\1 ≥ \2", s)
        s = re.sub(r"!(?=\d)", "−", s)
    s = re.sub(r"^Sucata Página: \d+\s*", "", s, flags=re.M)
    s = re.sub(r"(?m)^FIM ITEM\s*$", "", s)
    s = re.sub(r"\s*\b\d{6}_\d{2}N\d{6}\b\s*", " ", s)
    s = re.sub(r"\n{2,}", "\n", s).strip()
    s = s.replace("/banco/pas/", "/banco/pas3/")
    for src in re.findall(r"\[\[img:([^|\]]+)\|", s):
        save_img(src)
    return s


questions = []
texts = {}
stats = {}
for y in range(2018, 2026):
    d = json.load(open(f"out/{y}.json"))
    G = {g["id"]: g for g in d["groups"]}
    items = [i for i in d["items"] if not i["lang"]]
    # 2016: a capa gera itens falsos 24 a 26 (só figuras) antes da prova: fica o último de cada número
    last = {i["n"]: k for k, i in enumerate(items)}
    items = [i for k, i in enumerate(items) if last[i["n"]] == k]
    # recortes (matemática que não sai como texto)
    for it in items:
        ov = OV.ITEMS.get(y, {}).get(it["n"])
        if not ov:
            continue
        if "st" in ov:
            keep = "\n".join(re.findall(r"\[\[img:[^\]]+\]\]", it["st"]))
            it["st"] = OV.build(ov["st"], y, f"ov{it['n']}", keep)
        if "op" in ov:
            it["op"] = {l: OV.build([b], y, f"ov{it['n']}{l}") for l, b in zip("ABCD", ov["op"])}
    for (gy, first), segs in OV.GROUPS.items():
        if gy == y:
            gid = next(i["g"] for i in items if i["n"] == first)
            G[gid]["st"] = OV.build(segs, y, f"ovt{first}") if segs else ""
    for (gy_, first), subs in OV.GROUPFIX.items():
        if gy_ == y:
            gid = next(i["g"] for i in items if i["n"] == first)
            for pat, rep in subs:
                G[gid]["st"] = re.sub(pat, rep, G[gid]["st"])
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
                texts[f"pas3-{y}-t{gid:02d}"] = ctx_text[gid]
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
            "id": f"pas3-{y}-{n:03d}",
            "src": "pas3",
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
            q["ctx"] = f"pas3-{y}-t{gid:02d}"
        questions.append(q)
        stats.setdefault(y, {}).setdefault(typ, 0)
        stats[y][typ] += 1

json.dump(questions, open(os.path.join(REPO, "src/data/banco/pas3.json"), "w"), ensure_ascii=False, separators=(",", ":"))
json.dump(texts, open(os.path.join(REPO, "src/data/banco/pas3_textos.json"), "w"), ensure_ascii=False, separators=(",", ":"))
print(len(questions), "itens;", len(texts), "textos-base")
for y, s in stats.items():
    print(y, s)
print("sem gabarito:", sum(1 for q in questions if q["ans"] is None and not q["nul"] and q["type"] != "essay"))
