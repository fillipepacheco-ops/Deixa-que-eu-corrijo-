import re
from load import load
FWD=[
 (r"progress\w* aritmet",{"PA: termo geral","PA: soma dos termos"}),
 (r"progress\w* geomet",{"PG: termo geral","PG: soma dos termos"}),
 (r"probabilidade",{"Probabilidade simples","Probabilidade condicional e eventos"}),
 (r"logaritm|\blog ?\(|\blog_|\bln ?\(|\blog \d",{"Logaritmo"}),
 (r"mediana",{"Mediana e moda"}),
 (r"desvio.padrao|varianc",{"Desvio padrão e variância"}),
 (r"media aritmet|media ponderad|media das|media dos valores|calcul\w* a media|media (anual|mensal|diaria|final|das notas)",{"Média aritmética e ponderada"}),
 (r"\bjuros",{"Juros e matemática financeira"}),
 (r"anagram|permutac",{"Permutação e arranjo","Princípio fundamental da contagem","Combinação"}),
 (r"pitagoras",{"Teorema de Pitágoras"}),
 (r"\bcilindr",{"Cilindros","Volume e capacidade"}),
 (r"\bcones?\b|tronco de cone",{"Cones","Volume e capacidade"}),
 (r"\besfera|semiesfer",{"Esferas","Volume e capacidade"}),
 (r"piramide",{"Pirâmides","Volume e capacidade"}),
 (r"matriz |determinante",{"Sistemas de equações","Expressões algébricas e fórmulas"}),
 (r"isomer",{"Isomeria"}),
 (r"entalpia",{"Termoquímica"}),
 (r"eletrolise|\bpilha",{"Eletroquímica (pilhas e eletrólise)"}),
 (r"meia.vida",{"Radioatividade","Efeito fotoelétrico, radioatividade e relatividade","Função exponencial"}),
 (r"meiose|mitose",{"Divisão celular (mitose e meiose)"}),
 (r"heredograma|\balelos?\b",{"Leis de Mendel e heredograma","Herança ligada ao sexo e grupos sanguíneos"}),
 (r"fotossintese",{"Fotossíntese","Metabolismo energético (respiração e fermentação)"}),
 (r"\bvacina",{"Sistema imunológico, vacinas e soros"}),
]
Q=load(); out=[]
for q in Q:
    subs={s for d,t,s in q["tags"]}
    ds={d for d,t,s in q["tags"]}
    sci=bool(ds & {"Matemática","Física","Química","Biologia"})
    if not sci: continue
    for r,exp in FWD:
        if re.search(r,q["_own"]) and not (subs & exp):
            out.append((q["id"],r[:18],sorted(subs)))
print(len(out))
for o in out: print(*o)
