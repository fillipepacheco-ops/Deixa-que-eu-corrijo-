import json
from PIL import Image
def sz(tag):
    if "[[img:" not in tag: return (0, 0)
    p = tag.split("[[img:")[1].split("|")[0].split("/banco/ita/")[1]
    return Image.open("/tmp/ita/out/img/" + p).size
tot = 0
for y in ["2019", "2020", "2021", "2022", "2023", "2024", "2025", "2026"]:
    d = json.load(open(f"/tmp/ita/out/{y}.json"))
    odd = []
    for q in d["questions"]:
        if not q["st"]: odd.append((q["n"], "sem enunciado")); continue
        sw, sh = sz(q["st"])
        hs = [sz(o)[1] for o in q["op"]]; ws = [sz(o)[0] for o in q["op"]]
        med = sorted(hs)[2]
        for L, h, w in zip("ABCDE", hs, ws):
            if h > 2.2 * med + 20 or h < 14 or w < 12: odd.append((q["n"], L, h, w))
        if sh > 2600: odd.append((q["n"], "enunciado alto", sh))
        if sh < 40: odd.append((q["n"], "enunciado baixo", sh))
    tot += len(odd)
    print(y, odd)
print("total", tot)
