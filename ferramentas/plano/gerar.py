#!/usr/bin/env python3
"""Gera ../../plano.js = dados (capítulos das apostilas + obras) + motor.js + tela.js.
Uso: python3 gerar.py /pasta/do/banco   (src/data/banco do ramo main: pas1, pas1_textos, pas2, pas3, enem e unb)
Cada bloco só recebe questões que a apostila já explicou até ali (cobertura.py): no máximo 1 termo técnico novo."""
import json,re,sys,os
from dados import U,O
from cobertura import Medidor,limpa
R=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..')
le=lambda n:json.load(open(os.path.join(sys.argv[1],n+'.json')))
b=le('pas1');TX=le('pas1_textos');MD=Medidor(sum([le(n) for n in('pas1','pas2','pas3','enem','unb')],[]));QQ={(q['y'],q['n']):q for q in b};fora=0
arq={'Matemática':'matematica','Física':'fisica','Química':'quimica','Biologia':'biologia','História':'historia','Geografia':'geografia','Filosofia':'filosofia','Sociologia':'sociologia','Língua Portuguesa':'gramatica','Literatura':'literatura','Artes':'artes'}
bom={(q['y'],q['n']) for q in b if not q.get('nul') and q.get('type')!='essay' and q.get('ans') not in(None,'')}
def itens(m):
    if not m: return []
    if isinstance(m,dict): return [tuple(i) for i in m['itens'] if tuple(i) in bom]
    return [(q['y'],q['n']) for q in b if (q['y'],q['n']) in bom and any(t[0]==f[0] and (not f[1] or t[1]==f[1]) and (not f[2] or t[2]==f[2]) for f in m for t in q['tags'])]
def espalha(l,n):
    l=sorted(set(l)); return l if len(l)<=n else [l[int((i+.5)*len(l)/n)] for i in range(n)]
units=[]
for m,l in U.items():
    mp=json.load(open(f'{R}/fontes/pas1-{arq[m]}.mapa.json'))
    LV=open(f'{R}/livros/pas1-{arq[m]}.html').read();caps=re.findall(r'data-t="([^"]*)"',LV)[1:];secs=[limpa(x) for x in re.split(r'(?=<section)',LV) if x.startswith('<section')][1:]
    assert len(secs)==len(caps)
    secs_b=[x for x in re.split(r'(?=<section)',LV) if x.startswith('<section')][1:]
    for i,(t,c,f,*k) in enumerate(l):
        k=k[0] if k else i+1
        s=sum([itens(mp[x]) for x in c if x],[]) or itens(mp[c[0]])
        lido=' '.join(secs[:max(c)+1]);w=min(len(set(s)),20);n0=len(set(s))
        s=[x for x in set(s) if len(MD.faltas(QQ[x]['st'],QQ[x]['op'],str(TX.get(QQ[x].get('ctx') or '','')),lido))<=1];fora+=n0-len(s)
        pal=sum(len(re.sub('<[^>]+>',' ',seco).split()) for seco in (secs_b[x] for x in c))//(2 if 'ª parte)' in t else 1)
        units.append(dict(id=f"{arq[m]}-{k:02d}",p=pal,m=m,t=t,f=f,w=w,o=int(t.startswith('Oficina')),b=arq[m],c=[caps[x] for x in c],q=[list(x) for x in espalha(s,16)]))
obras=[]
T=json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'obras.json')))
for i in range(1,71):
    a,m,c=O[i]; u=[x for x in range(len(U[m])) if c in U[m][x][1] and not U[m][x][0].startswith('Oficina')][0]
    obras.append(dict(id=f'obra-{i}',t=T[str(i)]['t'],a=a,k=T[str(i)]['k'],l=f"{arq[m]}-{(U[m][u][3] if len(U[m][u])>3 else u+1):02d}"))
j=lambda x:json.dumps(x,ensure_ascii=False,separators=(',',':')).replace('},{','},\n{')
p=lambda n:open(os.path.join(os.path.dirname(os.path.abspath(__file__)),n)).read()
open(f'{R}/plano.js','w').write('/* GERADO por ferramentas/plano/gerar.py. Editar lá (dados.py, motor.js, tela.js), não aqui. */\n(function(){\nconst PLANO_UNIDADES='+j(units)+';\nconst PLANO_OBRAS='+j(obras)+';\n'+p('motor.js')+p('tela.js')+'})();\n')
print(len(units),'tarefas,',len(obras),'obras;',fora,'questões cortadas; sem itens:',[u['id'] for u in units if not u['q']],'; menos de 4:',[(u['id'],len(u['q'])) for u in units if len(u['q'])<4])
