import json
G = json.load(open("gabaritos.json"))
for k in G:
    d = json.load(open(f"out/{k}.json"))
    its = {i["n"]: i for i in d["items"]}
    g = G[k]; bad = []
    for n, it in its.items():
        a = g.get(str(n), "?"); hasop = len(it["op"]) >= 3
        if a in "ABD" and not hasop: bad.append((n, a, "sem opções", len(it["op"])))
        if hasop and a not in ("A", "B", "C", "D", "X"): bad.append((n, a, "opções mas gab"))
        if not it["st"].strip(): bad.append((n, "vazio"))
    print(k, len(its), bad)
