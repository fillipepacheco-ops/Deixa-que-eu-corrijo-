#!/usr/bin/env python3
"""Tira o padrão C E C E dos treinos e simulados: muda a ordem dos itens, junto com o gabarito comentado, e renumera.
Uso: python3 ferramentas/embaralha_treinos.py pas2-redacao [outro-livro ...]    (sem nome: só mede todos os livros)
Mexe em fontes/<livro>.html e livros/<livro>.html (abrir antes com apostilas_cifra.py) e faz a MESMA ordem nos dois.
Itens de um texto de apoio (caixa no meio do treino, "(Texto N)" ou faixa em FAIXAS) só trocam de lugar entre si.
Por isso, nenhum item pode depender do anterior ("na situação do item anterior", "nesse caso", "ela"): o script para e avisa."""
import re,sys,os,glob,random,html
R=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..')
# o bloco vai do treino (ou do item 1, nos simulados antigos sem essa caixa) até o fim do gabarito
BL=re.compile(r'<div class="(?:treino">|item"><span class="n">1</span>).*?<div class="gab">.*?</div>',re.S)
IT=re.compile(r'(<div class="item"><span class="n">)(\d+)(</span><div>.*?</div><span class="ce">C<span></span>\s*E<span></span></span></div>)',re.S)
GB=re.compile(r'(<p><span class=")([CE])(">\s*)(\d+)( [CE]</span>.*?</p>)',re.S)
DEP=re.compile(r'item anterior|item seguinte|afirmação anterior|^(Nesse caso|Eles? |Elas? |Nesta situação|Nessa situação)',re.I)
# último item de cada grupo, quando o texto diz "itens de 1 a 5" fora da caixa: (livro, começo da faixa no HTML do capítulo)
FAIXAS=re.compile(r'[Ii]tens (?:de )?(\d+) a (\d+)')
def seqs(s):return [''.join(m[2] for m in GB.finditer(b)) for b in BL.findall(s)]
def grupos(b,antes,n):
    """grupo de cada item: muda a cada caixa de texto, a cada rótulo (Texto N) ou limite de faixa"""
    lim={int(z) for a,z in FAIXAS.findall(re.sub('<[^>]+>','',antes+b.split('<div class="gab">')[0])) if int(z)<=n}
    g=[];k=0;fim=0;rot=None
    for m in IT.finditer(b):
        r=re.match(r'\(Texto \d+\)',re.sub('<[^>]+>','',m[3]).strip());r=r and r[0]
        if (g and re.search('<div class="(texto-base|poema)"',b[fim:m.start()])) or (int(m[2])-1 in lim) or (g and r!=rot):k+=1
        g.append(k);fim=m.end();rot=r
    return g
def ruim(q):
    n=len(q)
    if re.search('C{5}|E{5}',q):return True
    if n>=6 and re.search('CECEC|ECECE',q):return True
    return n in(4,5) and all(a!=b for a,b in zip(q,q[1:]))
def ordem(q,g,rd,uso,ant):
    n=len(q);cand=[]
    for _ in range(600):
        o=[]
        for k in sorted(set(g)):
            i=[j for j in range(n) if g[j]==k];rd.shuffle(i);o+=i
        s=''.join(q[j] for j in o)
        if len(cand)<25 and not ruim(s) and s!=ant:cand.append((uso.get(s,0)+uso.get(s[0],0)/8,o,s))
    if not cand:return o,''.join(q[j] for j in o)
    m=min(c[0] for c in cand);_,o,s=rd.choice([c for c in cand if c[0]<=m+.3]);return o,s
def faz(nome):
    A={d:open(f'{R}/{d}/{nome}.html',encoding='utf-8').read() for d in('fontes','livros')}
    B={d:list(BL.finditer(s)) for d,s in A.items()};assert len(B['fontes'])==len(B['livros']),nome
    assert seqs(A['fontes'])==seqs(A['livros']),nome+': fonte e livro diferem'
    ords=[];uso={};ant='';l=A['livros']
    for x,m in enumerate(B['livros']):
        b=m[0];q=''.join(y[2] for y in GB.finditer(b));its=list(IT.finditer(b));assert len(its)==len(q),(nome,x)
        for y in its:
            t=html.unescape(re.sub('<[^>]+>','',y[3])).strip()
            if DEP.search(t) and grupos(b,'',len(q))[int(y[2])-1:int(y[2])]==[0]:sys.exit(f'{nome}, treino {x}, item {y[2]} depende do anterior: {t[:90]}')
        ini=l.rfind('<section',0,m.start());g=grupos(b,l[ini:m.start()],len(q))
        o,s=ordem(q,g,random.Random(f'{nome}|{x}|{len(q)}|{q}'),uso,ant);uso[s]=uso.get(s,0)+1;uso[s[0]]=uso.get(s[0],0)+1;ant=s;ords.append(o)
    for d,s in A.items():
        out=[];p=0
        for m,o in zip(B[d],ords):
            b=m[0]
            for P,f in((IT,lambda y,n:y[1]+str(n)+y[3]),(GB,lambda y,n:y[1]+y[2]+y[3]+str(n)+y[5])):
                L=list(P.finditer(b));r=[];z=0
                for n,(v,j) in enumerate(zip(L,o),1):r+=[b[z:v.start()],f(L[j],n)];z=v.end()
                b=''.join(r)+b[z:]
            out+=[s[p:m.start()],b];p=m.end()
        open(f'{R}/{d}/{nome}.html','w',encoding='utf-8').write(''.join(out)+s[p:])
def mede(nome):
    Q=seqs(open(f'{R}/livros/{nome}.html',encoding='utf-8').read());tr=sum(a!=b for q in Q for a,b in zip(q,q[1:]));n=sum(len(q)-1 for q in Q)
    p=sum(all(a!=b for a,b in zip(q,q[1:])) for q in Q);print(f'{nome:18} troca {100*tr//n}%  alternados {p}/{len(Q)}  começa com C {sum(q[0]=="C" for q in Q)}/{len(Q)}  sequências diferentes {len(set(Q))}')
if __name__=='__main__':
    N=sys.argv[1:]
    for x in N:faz(x)
    for x in N or sorted(os.path.basename(f)[:-5] for f in glob.glob(R+'/livros/pas*.html')):mede(x)
