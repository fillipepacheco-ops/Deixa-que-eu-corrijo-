import json,re,subprocess,sys,collections
F={2016:"c3e69d77-2016.pdf",2017:"cb97785c-2017.pdf",2018:"05f6f920-2018.pdf",2019:"1dbc0e6e-2019.pdf",2020:"6d1a868e-2020.pdf",2021:"0370814e-2021.pdf",2022:"e4692c27-2022.pdf",2023:"eedd6e59-2023.pdf",2024:"1e608e86-2024.pdf",2025:"073669d9-2025.pdf"}
def norm(w): return re.sub(r"[^0-9a-zà-ÿ]","",w.lower())
for y in (list(map(int,sys.argv[1:])) or F):
    d=json.load(open(f"out/{y}.json"))
    txt=" ".join([g["st"] for g in d["groups"]]+[i["st"]+" "+" ".join(i["op"].values()) for i in d["items"]])
    T=" "+" ".join(norm(w) for w in re.split(r"[\s\-/]+",re.sub(r"[_^]\{([^}]*)\}",r"\1",re.sub(r"\[\[img:[^\]]+\]\]"," ",txt))) if norm(w))+" "
    raw=subprocess.run(["pdftotext","/mnt/user-data/uploads/"+F[y],"-"],capture_output=True,text=True).stdout
    i=raw.find("PARTE 2"); i = i if i>0 else raw.find("PARTE II")
    raw=raw[max(i,0):]
    miss=[]
    for line in raw.split("\n"):
        ws=[norm(w) for w in re.split(r"[\s\-/]+",line) if norm(w)]
        if len(ws)<5 or "rascunho" in line or "transcrever" in line or "CEBRASPE" in line: continue
        if " "+" ".join(ws[1:-1])+" " not in T: miss.append(line[:110])
    print(y,len(miss)); [print("   ",l) for l in miss[:40]]
