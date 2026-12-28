import re,json,random,base64,io,sys,os,gzip
from PIL import Image,ImageDraw,ImageFont
from latex2mathml.converter import convert
tex=lambda t,b=False:re.sub(r' xmlns="[^"]+"','',convert(t,display='block' if b else 'inline'))
SRC,K,TIT,SUB=sys.argv[1].split(','),*sys.argv[2:5]
esc=lambda s:s.replace('&','&amp;').replace('<','&lt;').replace('>','&gt;')
CD="font-family:ui-monospace,Menlo,Consolas,monospace;font-size:.88em;overflow-wrap:anywhere;-webkit-hyphens:none;hyphens:none"
def f(s):
    M=[]
    def g(m):M.append(tex(m[1]));return f'\x01{len(M)-1}\x01'
    s=re.sub(r'\[\[(.+?)\]\]',g,s)
    def cod(m):M.append('<code class="cd" style="'+CD+'">'+esc(m[1])+'</code>');return f'\x01{len(M)-1}\x01'
    s=re.sub(r'`([^`]+)`',cod,s)
    s=re.sub(r'(?<![\d.,])(\d[\d.,]*\d|\d) / (\d[\d.,]*\d|\d)',lambda m:g([0,r'\dfrac{\text{%s}}{\text{%s}}'%m.groups()]),s)
    return re.sub('\x01(\\d+)\x01',lambda m:M[int(m[1])],f0(s))
def f0(s):
    s=re.sub(r'\*\*(.+?)\*\*',r'<strong>\1</strong>',esc(s));s=re.sub(r'(?<![\w*])\*([^*]+?)\*(?!\w)',r'<em>\1</em>',s)
    return re.sub(r'(?<!\d)1/12(?!\d)','<math><mfrac><mn>1</mn><mn>12</mn></mfrac></math>',re.sub(r'(?<![\d.])([345]|3,5|12)/12(?!\d)',r'<math><mfrac><mn>\1</mn><mn>12</mn></mfrac></math>',s))
BT={'pas':'pas','dica':'dica','pega':'pega','ex':'ex'};rnd=random.Random(8112);bag=[]
def lista(ls):return '<ul>'+''.join(f'<li>{f(x)}</li>' for x in ls)+'</ul>'
vf=lambda c:'<td style="text-align:center;font-weight:800;color:%s;background:%s">%s</td>'%(('#0B7A43','#E3F6EC' if '*' in c else 'transparent','V') if 'V' in c else ('#C2334B','#FBE3E7' if '*' in c else 'transparent','F'))
caps=[];cap=None;nq=0
def fecha():
    global tab,ul
    if tab:
        n=len(tab[0]);assert all(len(r)==n for r in tab),(cap['t'],tab)
        cap['h'].append('<table><thead><tr>'+''.join(f'<th>{f(c)}</th>' for c in tab[0])+'</tr></thead><tbody>'+''.join('<tr>'+''.join(vf(c) if K=='raciocinio' and c in('V','F','**V**','**F**') else f'<td>{f(c)}</td>' for c in r)+'</tr>' for r in tab[1:])+'</tbody></table>');tab=[]
    if ul:cap['h'].append(lista(ul));ul=[]
def fechabox():
    global box
    if box:
        k,t,ls=box;p='';li=[]
        for x in ls:
            if x.startswith('- '):li.append(x[2:])
            else:p+=f'<p>{f(x)}</p>'
        cap['h'].append(f'<div class="box {k}"><b class="t">{f(t)}</b>{p}{lista(li) if li else ""}</div>');box=None
tab=[];ul=[];box=None;q=None
NOVA={"|Tipo|Vontades|Atos|Exemplo|","|Licença|Autorização|"}
for l in ''.join(open('/home/claude/w/'+x).read()+'\n' for x in SRC).split('\n'):
    if not l.strip():continue
    if l[0]=='@':
        if cap:fecha();fechabox()
        t,s=l[1:].split('|');cap=dict(t=t,s=s,h=[],q=[]);caps.append(cap);q=None;continue
    if l[0]=='>':
        fecha();fechabox();k,t,x=l[1:].split('|',2);box=[k,t,[x]];continue
    if box and l.startswith('- '):
        # item continua a caixa só se ela abriu com lista
        if box[2][0].startswith('- '):box[2].append(l);continue
    if l[0]=='?':fecha();fechabox();q=dict(e=l[1:],o=[],c='');cap['q'].append(q);continue
    if q is not None:
        if l[0]=='*':q['o'].append((1,l[1:]));continue
        if l[0]=='-':q['o'].append((0,l[1:]));continue
        if l[0]=='!':q['c']=l[1:];continue
        sys.exit('q? '+l)
    fechabox()
    if l[0]=='~':fecha();cap['h'].append('<div class="dz" style="text-align:center;margin:8px 0">'+l[1:]+'</div>');continue
    if l.startswith('$ '):
        # bloco de comando: linhas seguidas ficam na mesma caixa
        fecha();a='<div class="cdb" style="'+CD+';background:#EEF3F5;border-left:4px solid #077391;border-radius:6px;padding:8px 10px;margin:6px 0 10px;text-align:left;line-height:1.55">';x=esc(l[2:])
        if cap['h'] and cap['h'][-1].startswith(a):cap['h'][-1]=cap['h'][-1][:-6]+'<br>'+x+'</div>'
        else:cap['h'].append(a+x+'</div>')
        continue
    if l[0]=='=':fecha();cap['h'].append(f'<div class="fm">{tex(l[1:],True)}</div>');continue
    if l.startswith('## '):fecha();cap['h'].append(f'<h2>{f(l[3:])}</h2>');continue
    if l[0]=='|':
        if ul:fecha()
        r=l.strip()[1:-1].split('|')
        if tab and len(r)!=len(tab[0]):fecha()
        # tabelas vizinhas de mesmo formato: linha de cabeçalho nova
        if tab and l in NOVA:fecha()
        tab.append(r);continue
    if l.startswith('- '):
        if tab:fecha()
        ul.append(l[2:]);continue
    fecha();cap['h'].append(f'<p>{f(l)}</p>')
fecha();fechabox()
out=[]
for i,c in enumerate(caps):
    h=f'<section class="cap" data-t="{c["t"]}"><div class="cap-topo"><span class="num">CAPÍTULO {i:02d}</span><h1 style="padding-right:34px">{c["t"]}</h1><p>{c["s"]}</p><div class="quad"><i style="background:#EFE61F"></i><i style="background:#1BA65E"></i><i style="background:#5DC5E2"></i><i style="background:#E72F77"></i></div></div>'+''.join(c['h'])
    if c['q']:
        g=[]
        h+=f'<div class="treino"><h2>{"Questões" if c["t"]=="Simulado final" else "Treino do capítulo"}</h2>'
        for n,q in enumerate(c['q'],1):
            assert len(q['o'])==5 and sum(a for a,_ in q['o'])==1 and q['c'] and len({b for _,b in q['o']})==5,q
            if not bag:bag=[0,1,2,3,4];rnd.shuffle(bag)
            k=bag.pop();ok=[b for a,b in q['o'] if a][0];no=[b for a,b in q['o'] if not a];rnd.shuffle(no);no.insert(k,ok);nq+=1
            h+=f'<div class="item"><span class="n">{n}</span><div><p>{f(q["e"])}</p>'+''.join(f'<p class="alt" style="margin:0 0 2px;padding-left:20px;text-indent:-20px;text-align:left"><strong>{"ABCDE"[j]})</strong> {f(o)}</p>' for j,o in enumerate(no))+'</div></div>'
            g.append(f'<p><strong>{n}.</strong> <span class="C">{"ABCDE"[k]}</span> {f(q["c"])}</p>')
        h+='</div>'
        for a in range(0,len(g),5):h+=f'<div class="gab"><b class="t">GABARITO COMENTADO{"" if len(g)<=6 else f" · {a+1} A {min(a+5,len(g))}"}</b>{"".join(g[a:a+5]) if len(g)!=6 else "".join(g)}</div>' if not(len(g)==6 and a) else ''
    out.append(h+'</section>')
html=''.join(out)
capa=json.load(open('/home/claude/w/capa.json')) # imagem webp em data URI, com o selo BACEN 2027
json.dump(dict(k=K,t=TIT,a=SUB,capa=capa,html=html),open(f'/home/claude/w/{K}.json','w'),ensure_ascii=False)
print(len(caps),'capítulos',nq,'questões',len(re.sub('<.*?>',' ',html).split()),'palavras');print([c['t'] for c in caps])
