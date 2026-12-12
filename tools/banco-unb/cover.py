"""Confere se cada linha do PDF (pdftotext) aparece no texto extraído."""
import json,re,subprocess,sys
def norm(w): return re.sub(r"[^0-9a-zà-ÿ]","",w.lower())
for k in sys.argv[1:]:
    d=json.load(open(f"out/{k}.json"))
    txt=" ".join([g["st"] for g in d["groups"]]+[i["st"]+" "+" ".join(i["op"].values()) for i in d["items"]])
    T=" "+" ".join(norm(w) for w in re.split(r"[\s\-/]+",re.sub(r"[_^]\{([^}]*)\}",r"\1",re.sub(r"\[\[img:[^\]]+\]\]"," ",txt))) if norm(w))+" "
    raw=subprocess.run(["pdftotext",f"/tmp/unbpdf/{k}.pdf","-"],capture_output=True,text=True).stdout
    miss=[]
    for line in raw.split("\n"):
        ws=[norm(w) for w in re.split(r"[\s\-/]+",line) if norm(w)]
        if len(ws)<5 or re.search(r"rascunho|transcrever|CEBRASPE|Caderno de Respostas|Espaço livre",line,re.I): continue
        if " "+" ".join(ws[1:-1])+" " not in T: miss.append(line[:110])
    print(k,len(miss)); [print("   ",l) for l in miss[:25]]
