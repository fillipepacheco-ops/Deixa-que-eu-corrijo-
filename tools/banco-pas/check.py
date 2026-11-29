import json
G = json.load(open("gabaritos.json"))
for y in range(2016, 2026):
    d = json.load(open(f"out/{y}.json"))
    its = {i["n"]: i for i in d["items"] if not i["lang"]}
    g = G.get(str(y))
    bad = []
    for n in range(11, 101):
        it = its.get(n)
        if not it:
            bad.append((n, "faltando")); continue
        if not g: continue
        a = g.get(str(n), "?")
        hasop = len(it["op"]) >= 3
        if a in ("A", "B", "C", "D") and not hasop and a not in ("C",):
            bad.append((n, a, "sem opções"))
        if a in ("E",) and hasop:
            bad.append((n, a, "com opções"))
        if hasop and a not in ("A", "B", "C", "D", "X"):
            bad.append((n, a, "opções mas gab"))
    print(y, len(its), bad[:12])
