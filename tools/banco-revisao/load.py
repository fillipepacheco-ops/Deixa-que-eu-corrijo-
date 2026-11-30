import json,re,unicodedata
R="/home/claude/deixa-que-eu-corrijo-/src/data/banco/"
def fold(s): return unicodedata.normalize("NFD",s.lower()).encode("ascii","ignore").decode()
def load():
    T={}
    for f in ("enem_textos","pas1_textos","pas2_textos"): T.update(json.load(open(R+f+".json")))
    Q=[]
    for f in ("enem","pas1","pas2"):
        for q in json.load(open(R+f+".json")):
            q["_own"]=fold(re.sub(r"\[\[img:[^\]]+\]\]"," ",q["st"]+" "+" ".join(q["op"])))
            q["_ctx"]=fold(re.sub(r"\[\[img:[^\]]+\]\]"," ",T.get(q.get("ctx",""),"")))
            q["_txt"]=q["_ctx"]+" "+q["_own"]
            Q.append(q)
    return Q
