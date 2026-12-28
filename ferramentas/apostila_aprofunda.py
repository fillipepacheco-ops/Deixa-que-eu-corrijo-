#!/usr/bin/env python3
r"""Aprofunda uma apostila já escrita: acrescenta teoria, itens resolvidos e treino aos capítulos e cria capítulos novos.
Uso: python3 ferramentas/apostila_aprofunda.py <etapa>-<materia> aprofunda.txt   (o .txt tem conteúdo aberto: NUNCA enviar ao repositório)
Formato do .txt (o miolo segue o de apostila_texto.py):
  @cap N              o texto entra no fim da teoria do capítulo N (índice antigo, 0 = primeiro); os "? C | ..." vão para o treino dele
  @novo N Título | subtítulo   capítulo novo logo depois do capítulo N antigo (vários seguidos ficam na ordem)
  @fim N nome         renomeia o capítulo N (o título)
  @troca N ;; texto antigo ;; texto novo     correção pontual no HTML do capítulo N
  @itens nome ;; ano/num ano/num ...         caixa do banco do capítulo atual (substitui a antiga); "@itens+ ;; ..." acrescenta a uma lista fechada
  @bloco Título do bloco do plano ;; pergunta      (só em capítulo novo) vira bloco próprio no plano; sem isso, o capítulo novo entra no bloco do capítulo anterior
Grava fontes/*.html, o mapa e, no PAS 1, os índices de ferramentas/plano/dados.py."""
import re,sys,json,subprocess,tempfile,os,ast
R=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..');nome,arq=sys.argv[1:3]
F=f'{R}/fontes/{nome}.html';MP=f'{R}/fontes/{nome}.mapa.json';s=open(F,encoding='utf-8').read();mp=json.load(open(MP))
s=re.sub(r'<!-- =+ CAP.*?-->','',s);cab,*caps=s.split('<section class="cap">');fim=''
i=caps[-1].rindex('</section>')+10;fim=caps[-1][i:];caps[-1]=caps[-1][:i]
mp+= [None]*(len(caps)-len(mp));assert len(mp)==len(caps),(len(mp),len(caps))
B=[]
for l in open(arq,encoding='utf-8').read().split('\n'):
    if l.startswith('@cap '):B.append(dict(t='cap',n=int(l[5:]),x=[],it=None,add=None,bl=None))
    elif l.startswith('@novo '):_,n,r=l.split(' ',2);B.append(dict(t='novo',n=int(n),h=r,x=[],it=None,add=None,bl=None))
    elif l.startswith('@fim '):
        _,n,r=l.split(' ',2);n=int(n);caps[n]=re.sub(r'<h1>.*?</h1>',f'<h1>{r}</h1>',caps[n],count=1)
    elif l.startswith('@troca '):
        a,o,w=[z.strip() for z in l[7:].split(' ;; ')];assert caps[int(a)].count(o)==1,('troca',a,caps[int(a)].count(o),o);caps[int(a)]=caps[int(a)].replace(o,w)
    elif l.startswith('@itens'):
        a,b=l.split(' ;; ');I=[[int(z) for z in v.split('/')] for v in b.split()]
        if a.startswith('@itens+'):B[-1]['add']=I
        else:B[-1]['it']={'nome':a[7:].strip(),'itens':I}
    elif l.startswith('@bloco '):B[-1]['bl']=[z.strip() for z in l[7:].split(' ;; ')]
    elif B:B[-1]['x'].append(l)
def html(t,x):
    with tempfile.TemporaryDirectory() as d:
        open(d+'/a','w').write(f'# {t}\n'+'\n'.join(x));r=subprocess.run([sys.executable,f'{R}/ferramentas/apostila_texto.py',d+'/a',d+'/b'],capture_output=True,text=True)
        if r.returncode:sys.exit(r.stderr[-900:])
        return re.search(r'<section class="cap">(.*?</section>)',open(d+'/b').read(),re.S)[1]
novos=[]
for b in B:
    if b['t']=='novo':novos.append(b);continue
    n=b['n'];h=html('X | y',b['x']);c=caps[n]
    corpo=h[h.index('</div></div>')+12:] if '</div></div>' in h else h
    corpo=corpo.replace('</section>','').strip();q='';g=''
    if '<div class="treino">' in corpo:
        corpo,tr=corpo.split('<div class="treino">');q=tr[tr.index('</h2>')+5:tr.index('<div class="gab">')];g=tr[tr.index('GABARITO COMENTADO</b>')+22:].rsplit('</div>',2)[0]
    if '<div class="treino">' in c:
        a,t=c.split('<div class="treino">',1);k=t.index('<div class="gab">')
        if q:
            n0=t[:k].count('class="ce"')
            q=re.sub(r'<span class="n">(\d+)</span>',lambda m:f'<span class="n">{int(m[1])+n0}</span>',q);g=re.sub(r'<span class="([CE])">(\d+) ',lambda m:f'<span class="{m[1]}">{int(m[2])+n0} ',g)
            e=t.index('</div>',k);t=t[:k]+q.strip()+'\n'+t[k:e]+g.strip()+'\n'+t[e:]
        c=a+corpo+'\n<div class="treino">'+t
    else:
        k=c.rindex('</section>');c=c[:k]+corpo+(('\n<div class="treino">'+tr) if q else '')+'\n</section>'
    caps[n]=c
    if b['it']:mp[n]=b['it']
    if b['add']:
        if isinstance(mp[n],dict):mp[n]['itens']+=[z for z in b['add'] if z not in mp[n]['itens']]
        else:sys.exit(f'cap {n}: @itens+ só em lista fechada')
out=[];M=[];ant={};nv=[]
for n,c in enumerate(caps):
    ant[n]=len(out);out.append(c);M.append(mp[n])
    for b in novos:
        if b['n']==n:nv.append((len(out),n,b));out.append(html(b['h'],b['x']));M.append(b['it'])
out=[re.sub(r'(<span class="num">)CAPÍTULO \d+',rf'\g<1>CAPÍTULO {i:02d}',c,count=1) for i,c in enumerate(out)]
open(F,'w',encoding='utf-8').write(cab+''.join(f'<section class="cap">{c}\n\n' for c in out)+fim);json.dump(M,open(MP,'w'),ensure_ascii=False,indent=1)
if nome.startswith('pas1-'):
    D=dict(zip('matematica fisica quimica biologia historia geografia filosofia sociologia gramatica literatura artes'.split(),['Matemática','Física','Química','Biologia','História','Geografia','Filosofia','Sociologia','Língua Portuguesa','Literatura','Artes']));m=D[nome[5:]]
    p=f'{R}/ferramentas/plano/dados.py';d=open(p,encoding='utf-8').read();ns={};exec(d,ns);U=ns['U'][m]
    U=[(t,[ant[x] for x in c],f,(k[0] if k else i+1)) for i,(t,c,f,*k) in enumerate(U)];prox=max(u[3] for u in U)+1
    for ix,n,b in nv:
        j=max(k for k,u in enumerate(U) if not u[0].startswith('Oficina') and min(u[1])<=ant[n]) if any(min(u[1])<=ant[n] for u in U) else 0
        if b['bl'] is None:
            if ix<ant[len(caps)-1] and not b['h'].startswith(('Formulário','Simulado','Quadro')):U[j]=(U[j][0],sorted(U[j][1]+[ix]),U[j][2],U[j][3])
        else:U.insert(j+1,(b['bl'][0],[ix],b['bl'][1],prox));prox+=1
    a=d.index(f"'{m}':[");e=d.index('\n],',a)
    d=d[:a]+f"'{m}':[\n"+',\n'.join(repr(u) for u in U)+','+d[e:]
    d=re.sub(rf"(\d+:\('(?:[^'\\]|\\.)*','{m}',)(\d+)\)",lambda z:f'{z[1]}{ant[int(z[2])]})',d)
    open(p,'w',encoding='utf-8').write(d)
print(len(out),'capítulos;',sum(c.count('class="ce"') for c in out),'itens de treino;',len(re.sub('<[^>]+>',' ',re.sub(r'<svg.*?</svg>','',' '.join(out),flags=re.S)).split()),'palavras')
