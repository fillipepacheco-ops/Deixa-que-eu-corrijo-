"""Empacota o Vestibular UnB para o app:
  src/data/banco/unb.json         itens (mesmo formato do PAS + cad: 2 ou 3)
  src/data/banco/unb_textos.json  textos-base {id: texto}
  public/banco/unb/ANO-CAD/*.png  figuras
Caderno 2 = Prova de Conhecimentos II; caderno 3 = Prova de Conhecimentos III.
A língua estrangeira (Conhecimentos I) fica de fora, como no PAS."""
import json, os, re, subprocess, sys
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "../banco-enem"))
from taxonomy import AREA, T, T1  # noqa: E402

REPO = os.path.abspath(os.path.join(HERE, "../.."))
KEYS = ["2019-2", "2019-3", "2022-2", "2022-3", "2023-2", "2023-3", "2024-2", "2024-3", "2025-2", "2025-3", "2026-2", "2026-3"]
IDX_H = [(d, t, s) for d, tops in T1.items() for t, subs in tops.items() for s in subs]
IDX_N = [(d, t, s) for d, tops in T.items() for t, subs in tops.items() for s in subs]
gab = json.load(open(os.path.join(HERE, "gabaritos.json")))
LC, CH = "Linguagens, Códigos e suas Tecnologias", "Ciências Humanas e suas Tecnologias"
AREA1 = {d: (CH if d in ("História", "Geografia", "Filosofia", "Sociologia") else LC) for d in T1}

manual, cur = {}, None
for line in open(os.path.join(HERE, "manual.txt")):
    line = line.split("#")[0].strip()
    if not line:
        continue
    if re.fullmatch(r"\d{4}-[23]", line):
        cur = line
        continue
    for tok in line.split():
        n, codes = tok.split(":")
        manual[(cur, int(n))] = codes.split(",")


def tag(code):
    return list((IDX_H if code[0] == "h" else IDX_N)[int(code[1:]) - 1])


# ---------------------------------------------------------------- recortes (alternativas que são figura)
DPI = 200
CROPS = {  # (página 1-based no PDF do caderno, x0, topo, x1, base) em pontos
    ("2019-3", 104): [(10, 348, 175, 439, 258), (10, 348, 262, 439, 345), (10, 348, 349, 439, 431), (10, 348, 435, 439, 518)],
    ("2019-3", 149): [(15, 351, 72, 513, 194), (15, 351, 194, 513, 302), (15, 351, 302, 513, 424), (15, 351, 424, 513, 530)],
    ("2023-3", 22): [(3, 60, 567, 147, 619), (3, 60, 628, 147, 679), (3, 60, 689, 147, 740), (3, 60, 749, 147, 800)],
    ("2023-3", 88): [(8, 60, 552, 155, 603), (8, 60, 616, 155, 668), (8, 60, 681, 155, 732), (8, 60, 745, 155, 796)],
    ("2024-3", 42): [(5, 339, 414, 452, 505), (5, 339, 513, 452, 609), (5, 339, 612, 452, 705), (5, 339, 712, 452, 804)],
    ("2023-3", 117): [(11, 335, 77, 474, 191), (11, 335, 201, 474, 316), (11, 335, 325, 474, 440), (11, 335, 449, 474, 561)],
    ("2025-3", 40): [(5, 74, 169, 133, 285), (5, 74, 307, 141, 411), (5, 207, 171, 266, 284), (5, 207, 311, 255, 407)],
}
TEXT_OPS = {
    ("2019-3", 73): ["210 e 210√2.", "210/√2 e 210.", "105 e 105√2.", "105/√2 e 105."],
    ("2025-3", 109): ["(πd_{1}^{2}/4)·√(2gh_{0}).", "(πd_{2}^{2}/4)·√(2gh_{0}).", "(πd_{1}^{2}/4)·√(2gh_{1}).", "(πd_{0}^{2}/4)·√(2gh_{0})."],
}
# fonte matemática de 2023-3 com codificação própria: letras trocadas (ex.: "(" = r, "&" = μ, "!x\"" = (x))
TEXTFIX = {"2023-3": [
    (r"razão \(\.", "razão r."), (r"rampa é &,", "rampa é μ,"), (r"triângulo /0\* é", "triângulo ACD é"),
    (r"1 - 2tg!β\"\.", "1 + 2 tg(β)."), (r'função R!\+"', "função f(x)"),
    (r'G!4" é o número[\s\S]*?massa das partículas\.',
     "n(v) é o número de moléculas e v é a velocidade, em m/s. Nessa distribuição, a velocidade média das moléculas, a uma temperatura T, "
     "é √(8kT/(mπ)), a velocidade mais provável de ser encontrada é √(2kT/m) e a velocidade quadrática média é √(3kT/m), "
     "em que k é a constante de Bolztmann e m é a massa das partículas."),
]}
GROUPFIX = {("2025-3", 41): [(r"\[\[img:/banco/unb/2025-3/t09-[123]\.png\|[\d.]+\]\]\n?", "")]}
STFIX = {("2025-3", 109): [(r"\n?\[\[img:/banco/unb/2025-3/q109-1\.png\|[\d.]+\]\]", "")],
         ("2019-3", 73): [(r"\n?\[\[img:/banco/unb/2019-3/q73-[12]\.png\|[\d.]+\]\]", "")]}


# 2026, Conhecimentos III: a última página é de largura inteira e o extrator a corta em duas colunas.
# Itens 114 a 120 e seus textos-base, conforme a prova.
_T114 = ("Os profissionais de tecnologia da informação (TI) brasileiros estão entre os mais requisitados em países da América do Norte e "
         "da Europa. Por exemplo, na Irlanda, a probabilidade de um desenvolvedor de software que trabalha na modalidade presencial ser "
         "brasileiro (evento I), considerando-se uma seleção aleatória, é igual a 0,75. A probabilidade de um desenvolvedor de software, nessas "
         "condições, ser promovido para cargo de gestão (evento II) é de 0,4.\n"
         "A partir dessas informações hipotéticas, julgue os itens subsequentes, relativos aos eventos descritos.")
_T117 = ("A respeito dos impactos da inteligência artificial (IA) e das redes sociais nos campos da saúde, do ambiente e da sociedade, "
         "julgue os itens a seguir.")
_T119 = ("Considerando que determinado jovem pretenda obter visto para os países A e B, que a obtenção dos vistos para esses países "
         "seja independente e que a probabilidade de aprovação do visto seja de 1/2 para o país A e de 3/4 para o país B, julgue os "
         "itens subsequentes.")
FULLPAGE = {"2026-3": {
    114: ("Caso a probabilidade de ambos os eventos ocorrerem conjuntamente seja igual a 0,3, esses eventos são independentes.", _T114),
    115: ("Os eventos descritos são complementares.", _T114),
    116: ("Os dois eventos serão mutuamente exclusivos se a probabilidade do conjunto resultante da intersecção entre eles for maior que zero.", _T114),
    117: ("As estratégias que podem reduzir os efeitos nocivos à saúde física e mental causados pelo uso excessivo de dispositivos "
          "tecnológicos de acesso às redes sociais na Internet incluem estabelecer um tempo de uso do celular e dedicar tempo a hobbies e "
          "interações face a face com amigos e familiares.", _T117),
    118: ("As IAs são consideradas sistemas inteligentes ecologicamente sustentáveis na medida em que seu funcionamento independe do "
          "consumo de bens naturais como a água.", _T117),
    119: ("A probabilidade de o jovem obter o visto de exatamente um dos países é igual a 1/2.", _T119),
    120: ("A probabilidade de o jovem não obter o visto de pelo menos um dos países é menor que 1/2.", _T119),
}}


# 2026: itens partidos entre colunas, textos-base trocados e trechos com símbolos musicais (viram recorte da prova)
ITEMFIX = {
    "2026-2": {
        "regroup": {26: 21, 27: 21, 28: 21, 29: 21},
        "gsub": {112: [(r"^[\s\S]*?(?=Igor Stravinsky nasceu)", "")]},
        "gset": {115: [(10, 28, 420, 567, 628), "Em relação à partitura precedente, que representa os compassos de 4 a 8 do balé A sagração da primavera, "
                       "de Igor Stravinsky, julgue os seguintes itens."]},
        "st": {116: ["No trecho apresentado, aparecem somente dois sinais que alteram a altura do som: o sustenido (#) e o bequadro (♮)."],
               117: [(10, 40, 684, 567, 709)], 119: [(10, 40, 722, 567, 780)]},
    },
    "2026-3": {
        "regroup": {35: 34, 36: 34, 37: 34},
        "gsub": {96: [(r"\[\[img:/banco/unb/2026-3/t33-1\.png\|[\d.]+\]\]\n\[\[img:/banco/unb/2026-3/t33-2\.png\|[\d.]+\]\]", "N(t) = 4/(1 + 8e^{(7 − t)/2})")]},
        "st": {34: ["O calor que entra na parte 1 é igual ao calor que sai da parte 2, sendo a variação de entropia do gás na parte 1 "
                    "positiva e de mesmo valor, em módulo, que a variação da entropia na parte 2, que é negativa."]},
    },
}


def build(key, n, tag, parts):
    out = []
    for k, p in enumerate(parts):
        out.append(crop(key, n, f"{tag}{k}", p) if isinstance(p, tuple) else p)
    return "\n".join(out)


def crop(key, n, letter, box):
    p, x0, y0, x1, y1 = box
    f = f"/tmp/unb_pages/{key}/p{p - 1:03d}.png"
    if not os.path.exists(f):
        subprocess.run(["pdftoppm", "-r", str(DPI), "-png", "-f", str(p), "-l", str(p), "-singlefile", f"/tmp/unbpdf/{key}.pdf", f[:-4]], check=True)
    s = DPI / 72
    im = Image.open(f).convert("RGB").crop((int(x0 * s), int(y0 * s), int(x1 * s), int(y1 * s)))
    fn = f"ov{n}{letter}.png"
    im.save(os.path.join(HERE, "out/img", key, fn))
    return f"[[img:/banco/unb/{key}/{fn}|{(x1 - x0) * 25.4 / 72:.1f}]]"


saved = set()


def save_img(src):
    m = re.match(r"/banco/unb/([\d-]+)/(.+)$", src)
    k, fn = m.group(1), m.group(2)
    dst_dir = os.path.join(REPO, "public/banco/unb", k)
    os.makedirs(dst_dir, exist_ok=True)
    dst = os.path.join(dst_dir, fn)
    if dst in saved:
        return
    saved.add(dst)
    im = Image.open(os.path.join(HERE, "out/img", k, fn)).convert("RGB")
    px = im.resize((max(1, im.width // 8), max(1, im.height // 8)))
    gray = all(abs(r - g) < 12 and abs(g - b) < 12 for r, g, b in px.getdata())
    if gray:
        im.convert("L").save(dst, optimize=True)
    else:
        im.quantize(colors=128, method=Image.Quantize.MEDIANCUT).save(dst, optimize=True)


SYM = {0xF0B0: "°", 0xF0D7: "×", 0xF061: "α", 0xF062: "β", 0xF067: "γ", 0xF064: "δ", 0xF044: "Δ", 0xF0AE: "→", 0xF06D: "μ", 0xF0BE: "—",
       0xF06C: "λ", 0xF0B4: "×", 0xF02D: "−", 0xF066: "φ", 0xF071: "θ", 0xF070: "π", 0xF0A3: "≤", 0xF0B3: "≥", 0xF0B1: "±",
       0xF0BB: "≈", 0xF0A5: "∞", 0xF077: "ω", 0xF072: "ρ", 0xF073: "σ", 0xF074: "τ", 0xF057: "Ω", 0xF0B7: "•", 0xF0AC: "←", 0xF0AB: "↔",
       0xF0BA: "≡", 0xF0B9: "≠", 0xF0DE: "⇒", 0xF0DB: "⇔", 0xF0CE: "∈", 0xF0C6: "∅", 0xF0E5: "∑", 0xF0F2: "∫", 0xF0D6: "√", 0xF0A2: "′"}


def clean(s, key=None):
    s = s.strip()
    for pat, rep in TEXTFIX.get(key, []):
        s = re.sub(pat, rep, s)
    s = "".join(SYM.get(ord(c), c) if 0xF000 <= ord(c) <= 0xF8FF else c for c in s)
    s = s.replace("", " ")
    s = re.sub(r"(?m)^\(cid:\d+\)\s*", "• ", s)
    s = re.sub(r"\(cid:\d+\)", "", s)
    s = re.sub(r"-+ ?PROVA DE CON(HECIMENTOS I+)?( ?-+)?\s*", "", s)
    s = re.sub(r"(?m)^HECIMENTOS I+ ?-+\s*", "", s)
    s = re.sub(r"(?m)^FIM ITEM\s*$", "", s)
    s = re.sub(r"\s*\b\d{6}_\d{2}N\d{4,6}\b\s*", " ", s)
    s = re.sub(r"\n{2,}", "\n", s).strip()
    for src in re.findall(r"\[\[img:([^|\]]+)\|", s):
        save_img(src)
    return s


questions, texts, stats = [], {}, {}
for key in KEYS:
    y, cad = int(key[:4]), int(key[-1])
    d = json.load(open(os.path.join(HERE, f"out/{key}.json")))
    G = {g["id"]: g for g in d["groups"]}
    items = d["items"]
    for (k, first), subs in GROUPFIX.items():
        if k == key:
            gid = next(i["g"] for i in items if i["n"] == first)
            for pat, rep in subs:
                G[gid]["st"] = re.sub(pat, rep, G[gid]["st"])
    for it in items:
        for pat, rep in STFIX.get((key, it["n"]), []):
            it["st"] = re.sub(pat, rep, it["st"])
        if (key, it["n"]) in CROPS:
            it["op"] = {l: crop(key, it["n"], l, b) for l, b in zip("ABCD", CROPS[(key, it["n"])])}
        if (key, it["n"]) in TEXT_OPS:
            it["op"] = dict(zip("ABCD", TEXT_OPS[(key, it["n"])]))
    fp = FULLPAGE.get(key, {})
    if fp:
        items = [i for i in items if i["n"] not in fp]
        gids = {}
        for n, (st, ctx) in sorted(fp.items()):
            if ctx not in gids:
                gids[ctx] = 900 + len(gids)
                d["groups"].append({"id": gids[ctx], "st": ctx})
                G[gids[ctx]] = d["groups"][-1]
            items.append({"n": n, "lang": None, "g": gids[ctx], "st": st, "op": {}})
        items.sort(key=lambda i: i["n"])
    fx = ITEMFIX.get(key, {})
    byn = {i["n"]: i for i in items}
    for n, to in fx.get("regroup", {}).items():
        byn[n]["g"] = byn[to]["g"]
    for n, subs in fx.get("gsub", {}).items():
        for pat, rep in subs:
            G[byn[n]["g"]]["st"] = re.sub(pat, rep, G[byn[n]["g"]]["st"])
    for n, parts in fx.get("gset", {}).items():
        G[byn[n]["g"]]["st"] = build(key, n, "t", parts)
    for n, parts in fx.get("st", {}).items():
        byn[n]["st"] = build(key, n, "s", parts)
    gy = gab[key]
    order = [g["id"] for g in d["groups"]]
    ctx_text = {}
    for k, gid in enumerate(order):
        st = clean(G[gid]["st"], key)
        # comando curto que só retoma o texto anterior herda esse texto
        if st and len(st) < 450 and "[[img:" not in st and re.search(r"\b(texto|obra|trecho|fragmento)", st, re.I):
            prev = []
            for back in order[max(0, k - 3):k][::-1]:
                ptxt = clean(G[back]["st"], key)
                words = re.findall(r"[A-ZÁÉÍÓÚÂÊÔÃÕ][\wÀ-ú]+(?: [a-zà-ú]{1,3})?(?: [A-ZÁÉÍÓÚÂÊÔÃÕ\d][\wÀ-ú]*)+", st)
                if any(w in ptxt for w in words if len(w) >= 8):
                    prev.insert(0, re.sub(r"\n[^\n]*(julgue|assinale|faça o que se pede)[^\n]*$", "", ptxt, flags=re.I))
            if prev:
                st = "\n".join(prev + [st])
        ctx_text[gid] = st
    for gid in order:
        if ctx_text[gid] and any(i["g"] == gid for i in items):
            texts[f"unb-{key}-t{gid:02d}"] = ctx_text[gid]
    for it in items:
        n = it["n"]
        a = gy.get(str(n))
        nop = len(it["op"])
        if nop >= 3:
            typ = "multiple_choice"
        elif a and re.fullmatch(r"\d{1,3}", a):
            typ = "numeric"
        elif a == "X" and re.search(r"despreze, para a marcação no Caderno de Respostas", it["st"]):
            typ = "numeric"  # tipo B anulado
        elif a == "TIPOD":
            typ = "essay"
        else:
            typ = "true_false"
        ans = {"multiple_choice": a if a in ("A", "B", "C", "D") else None,
               "numeric": str(int(a)) if a and a.isdigit() else None,
               "true_false": a if a in ("C", "E") else None, "essay": None}[typ]
        codes = manual.get((key, n), [])
        tags = [tag(c) for c in codes]
        disc = tags[0][0] if tags else "Interdisciplinar"
        area = AREA.get(disc) or AREA1.get(disc, "Interdisciplinar")
        q = {"id": f"unb-{y}-{cad}-{n:03d}", "src": "unb", "y": y, "cad": cad, "n": n, "area": area, "d": disc, "tags": tags,
             "st": clean(it["st"], key), "op": [clean(it["op"].get(l, ""), key) for l in "ABCD"] if typ == "multiple_choice" else [],
             "ans": ans, "nul": a == "X", "type": typ}
        if ctx_text.get(it["g"]):
            q["ctx"] = f"unb-{key}-t{it['g']:02d}"
        questions.append(q)
        stats.setdefault(key, {}).setdefault(typ, 0)
        stats[key][typ] += 1

json.dump(questions, open(os.path.join(REPO, "src/data/banco/unb.json"), "w"), ensure_ascii=False, separators=(",", ":"))
json.dump(texts, open(os.path.join(REPO, "src/data/banco/unb_textos.json"), "w"), ensure_ascii=False, separators=(",", ":"))
print(len(questions), "itens;", len(texts), "textos-base")
for k, s in stats.items():
    print(k, s)
print("sem gabarito:", sum(1 for q in questions if q["ans"] is None and not q["nul"] and q["type"] != "essay"))
print("sem classificação:", sum(1 for q in questions if not q["tags"]))
