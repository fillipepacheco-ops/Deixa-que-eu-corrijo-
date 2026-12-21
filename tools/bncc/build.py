"""
Gera src/data/bncc/bncc.json a partir do dataset aberto bncc-dev/bncc-dados (MIT),
extraído dos arquivos oficiais do MEC (downloadbncc.mec.gov.br).
Uso: python3 tools/bncc/build.py <pasta do bncc-dados>
"""
import json, sys, os

src = sys.argv[1]
d = lambda f: json.load(open(os.path.join(src, "dados", "bncc-2018", f)))
ef, em, est = d("ensino-fundamental.json"), d("ensino-medio.json"), d("estrutura.json")

oc_name = {c["id"]: c["nome"] for c in ef["contextos_organizacao"] + em["contextos_organizacao"]}
comp_area = {c["id"]: c["area"] for c in est["componentes_curriculares"]}

hab = []
for h in ef["habilidades"]:
    ocs = "; ".join(oc_name.get(o, "") for o in (h.get("objetos_conhecimento") or []))
    hab.append([h["codigo"], h["texto"], h["componente"], ",".join(str(a) for a in h["anos"]), ocs])
for h in em["habilidades"]:
    hab.append([h["codigo"], h["texto"], h["componente"] or h["area"], "EM", ""])

ce = {}
for c in est["competencias_especificas"]:
    key = c.get("componente") or c.get("area")
    ce.setdefault(key, []).append([c["numero"], c["texto"]])
for k in ce:
    ce[k].sort()

out = {
    "fonte": "BNCC 2018 (MEC) via bncc-dev/bncc-dados (MIT)",
    "h": hab,
    "ce": {k: [t for _, t in v] for k, v in ce.items()},
    "compArea": comp_area,
}
dest = os.path.join(os.path.dirname(__file__), "..", "..", "src", "data", "bncc", "bncc.json")
json.dump(out, open(dest, "w"), ensure_ascii=False, separators=(",", ":"))
print(len(hab), "habilidades;", sum(len(v) for v in ce.values()), "competências →", dest)
