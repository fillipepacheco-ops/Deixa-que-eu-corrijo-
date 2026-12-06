import json
from PIL import Image
def sz(tag):
    if "[[img:" not in tag: return (0, 0)
    p = tag.split("[[img:")[1].split("|")[0].split("/banco/ime/")[1]
    return Image.open("/tmp/ime/out/img/" + p).size
tot = 0
for y in range(2019, 2027):
    d = json.load(open(f"/tmp/ime/out/{y}.json"))
    odd = []
    for q in d["questions"]:
        sw, sh = sz(q["st"])
        hs = [sz(o)[1] for o in q["op"]]; ws = [sz(o)[0] for o in q["op"]]
        med = sorted(hs)[2]
        for L, h, w in zip("ABCDE", hs, ws):
            if h > 2.2 * med + 20 or h < 20 or w < 14: odd.append((q["n"], L, h, w))
        if sh > 2400: odd.append((q["n"], "alto", sh))
        if sh < 40: odd.append((q["n"], "baixo", sh))
    tot += len(odd)
    print(y, odd)
print("total", tot)
