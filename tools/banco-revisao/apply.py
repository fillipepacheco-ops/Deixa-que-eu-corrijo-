import json,re,sys
sys.path.insert(0,"/home/claude/enem")
from taxonomy import T,T1
R="/home/claude/deixa-que-eu-corrijo-/src/data/banco/"
IDX=[(d,t,s) for d,tops in T.items() for t,subs in tops.items() for s in subs]
IDX1=[(d,t,s) for d,tops in T1.items() for t,subs in tops.items() for s in subs]
byname={}
for i,x in enumerate(IDX): byname.setdefault(x[2],("n",i+1,x))
for i,x in enumerate(IDX1): byname.setdefault(x[2],("h",i+1,x))
fx={}
for line in open("fixes.txt"):
    if not line.strip(): continue
    i,rest=line.split(":",1); fx[i.strip()]=[byname[s.strip()] for s in rest.split("|")]
# manual files
def patch_manual(path, year, key, codes):
    L=open(path).read().split("\n"); cur=None
    for k,l in enumerate(L):
        if re.fullmatch(r"\d{4}",l.strip()): cur=l.strip(); continue
        if cur!=year: continue
        toks=l.split()
        for j,t in enumerate(toks):
            if t.split(":")[0]==key:
                toks[j]=f"{key}:{codes}"; L[k]=" ".join(toks); open(path,"w").write("\n".join(L)); return True
    return False
for f in ("enem","pas1","pas2"):
    Q=json.load(open(R+f+".json")); area={}
    for q in Q: area.setdefault(q["d"],q["area"])
    n=0
    for q in Q:
        if q["id"] not in fx: continue
        e=fx[q["id"]]; q["tags"]=[list(x[2]) for x in e]
        if f!="enem":
            q["d"]=q["tags"][0][0]; q["area"]=area.get(q["d"],q["area"])
        else:
            q["d"]=q["tags"][0][0] if not q.get("lang") else q["d"]
        y=str(q["y"]); num=str(q["n"])
        if f=="enem":
            codes=",".join(str(x[1]) for x in e)
            ok=patch_manual("/home/claude/enem/manual.txt" if q["n"]>90 else "/home/claude/enem/manual1.txt", y, num, codes)
        else:
            codes=",".join(f"{x[0]}{x[1]}" for x in e)
            ok=patch_manual("/home/claude/pas/manual.txt" if f=="pas1" else "/home/claude/pas2/manual.txt", y, num, codes)
        assert ok,(q["id"])
        n+=1
    json.dump(Q,open(R+f+".json","w"),ensure_ascii=False,separators=(",",":"))
    print(f,n)
print(len(fx))
