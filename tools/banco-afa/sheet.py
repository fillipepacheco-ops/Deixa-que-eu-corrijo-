"""Folhas de revisão: para cada questão, o fim do enunciado + as 4 alternativas lado a lado.
    python3 sheet.py ANO [inicio fim]  ->  /tmp/afa/sheet_ANO_i.png"""
import json, re, sys
from PIL import Image, ImageDraw

Y = int(sys.argv[1])
a, b = (int(sys.argv[2]), int(sys.argv[3])) if len(sys.argv) > 3 else (1, 64)
d = json.load(open(f"/tmp/afa/out/{Y}.json"))
W, RH = 1800, 150


def load(tag):
    m = re.search(r"/banco/afa/\d+/([^|\]]+)", tag)
    return Image.open(f"/tmp/afa/out/img/{Y}/{m.group(1)}").convert("L") if m else None


qs = [q for q in d["questions"] if a <= q["n"] <= b]
for page in range(0, len(qs), 14):
    chunk = qs[page:page + 14]
    rows = []
    for q in chunk:
        st = load(q["st"])
        st = st.crop((0, max(0, st.height - 160), st.width, st.height))
        st.thumbnail((360, RH))
        ops = [load(o) for o in q["op"]]
        row = Image.new("L", (W, RH + 8), 255)
        dr = ImageDraw.Draw(row)
        dr.text((2, 2), str(q["n"]), fill=0)
        row.paste(st, (22, 4))
        x = 400
        for i, o in enumerate(ops):
            o = o.copy()
            o.thumbnail((340, RH))
            dr.text((x, 2), "ABCD"[i], fill=0)
            row.paste(o, (x + 12, 4))
            dr.rectangle((x + 11, 3, x + 13 + o.width, 5 + o.height), outline=160)
            x += 352
        dr.line((0, RH + 6, W, RH + 6), fill=120)
        rows.append(row)
    sh = Image.new("L", (W, sum(r.height for r in rows)), 255)
    y = 0
    for r in rows:
        sh.paste(r, (0, y))
        y += r.height
    sh.save(f"/tmp/afa/sheet_{Y}_{page // 14}.png")
    print(f"/tmp/afa/sheet_{Y}_{page // 14}.png")
