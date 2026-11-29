import json, re, sys
y = sys.argv[1]
d = json.load(open(f"out/{y}.json"))
its = [i for i in d["items"] if not i["lang"]]
gs = {}
for i in its:
    gs.setdefault(i["g"], []).append(i)
G = {g["id"]: g for g in d["groups"]}
for gid, lst in gs.items():
    t = re.sub(r"\[\[img:[^\]]+\]\]", "[fig]", G[gid]["st"]).replace("\n", " ")
    print(f"## g{gid}: {t[:110]}")
    for i in lst:
        s = re.sub(r"\[\[img:[^\]]+\]\]", "[fig]", i["st"]).replace("\n", " ")
        print(f" {i['n']}: {s[:80]}")
