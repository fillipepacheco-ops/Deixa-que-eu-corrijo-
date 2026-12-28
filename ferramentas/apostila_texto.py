#!/usr/bin/env python3
r"""Transforma um texto simples na fonte HTML da apostila (formato do modelo), para escrever mais rápido.
Uso: python3 ferramentas/apostila_texto.py texto.txt fontes/<etapa>-<materia>.html "Texto da caixa COMO USAR (HTML)"
O texto.txt tem o conteúdo aberto da apostila: NUNCA enviar ao repositório.
  # Título | subtítulo      novo capítulo
  ## Título                 h2
  - item  /  1. item        listas
  |a|b                      tabela (a primeira linha é o cabeçalho; até 4 colunas)
  >pas|dica|pega texto      caixa; parágrafos separados por " // "
  >ex TÍTULO:: texto        caixa de exemplo com título
  @@texto||fonte            texto-base
  ~ verso / verso||fonte    poema (" // " separa estrofes)
  <figure ...>...</figure>  figura SVG em uma linha só
  $$ \[ ... \]              fórmula em destaque (linha própria ou parágrafo de caixa)
  ? C | afirmação | comentário    item do treino (C ou E)
  ?? texto                  texto de apoio no meio do treino (antes dos itens a que se refere)
  **negrito**  *itálico*  ~~riscado~~ ; HTML puro também passa. Não use * nem | dentro de fórmula."""
import re,sys
A=open(sys.argv[1],encoding='utf-8').read()
Q='<div class="quad"><i style="background:#EFE61F"></i><i style="background:#1BA65E"></i><i style="background:#5DC5E2"></i><i style="background:#E72F77"></i></div>'
def il(s):
    s=re.sub(r'~~(.*?)~~',r'<s>\1</s>',s)
    s=re.sub(r'\*\*\*(.+?)\*\*\*',r'<strong><em>\1</em></strong>',s)
    s=re.sub(r'\*\*(.+?)\*\*',r'<strong>\1</strong>',s)
    s=re.sub(r'\*(.+?)\*',r'<em>\1</em>',s)
    return re.sub(r'(</(?:em|strong|s)>) (<(?:em|strong|s)>)',r'\1&#32;\2',s)
NM={'pas':'OLHO NO PAS','dica':'DICA','pega':'PEGADINHA','ex':'EXEMPLO'}
fm=lambda p:f'<div class="fm">{p[2:].strip()}</div>' if p.startswith('$$') else f'<p>{il(p)}</p>'
caps=[]
for ch in re.split(r'^# ',A,flags=re.M)[1:]:
    L=ch.strip().split('\n');t,sub=[x.strip() for x in L[0].split(' | ')];o=[];tr=[];i=1
    while i<len(L):
        l=L[i].strip()
        if not l:i+=1;continue
        if l.startswith('### '):o.append(f'<h3>{il(l[4:])}</h3>')
        elif l.startswith('## '):o.append(f'<h2>{il(l[3:])}</h2>')
        elif l.startswith('- ') or l.startswith('1. '):
            k=l[:2];tag='ul' if k=='- ' else 'ol';n=2 if k=='- ' else 3;b=[]
            while i<len(L) and L[i].startswith(k):b.append(f'<li>{il(L[i][n:].strip())}</li>');i+=1
            o.append(f'<{tag}>\n'+'\n'.join(b)+f'\n</{tag}>');continue
        elif l.startswith('|'):
            b=[]
            while i<len(L) and L[i].startswith('|'):
                c='th' if not b else 'td';b.append('<tr>'+''.join(f'<{c}>{il(x.strip())}</{c}>' for x in L[i][1:].split('|'))+'</tr>');i+=1
            assert len({r.count('</t') for r in b})==1,(t,b[0],[r for r in b if r.count('</t')!=b[0].count('</t')])
            o.append('<table>\n'+'\n'.join(b)+'\n</table>');continue
        elif l.startswith('@@'):
            x,f=l[2:].split('||');o.append(f'<div class="texto-base"><p>{il(x)}</p><p class="fonte">{il(f)}</p></div>')
        elif l.startswith('~ '):
            x,f=l[2:].split('||');o.append('<div class="poema">'+il(x.strip()).replace(' // ','\n\n').replace(' / ','\n')+f'<span class="fonte">{il(f)}</span></div>')
        elif l.startswith('>'):
            k,x=l[1:].split(' ',1);h=NM[k]
            if k=='ex' and '::' in x:h,x=x.split('::',1)
            o.append(f'<div class="box {k}"><b class="t">{h}</b>\n'+''.join(fm(p.strip()) for p in x.split(' // '))+'</div>')
        elif l.startswith('<figure'):o.append(l)
        elif l.startswith('$$'):o.append(fm(l))
        elif l.startswith('?? '):tr.append(l[3:])
        elif l.startswith('? '):tr.append([x.strip() for x in l[2:].split(' | ')])
        else:o.append(f'<p>{il(l)}</p>')
        i+=1
    q=[x for x in tr if isinstance(x,list)]
    if tr:
        assert all(len(x)==3 and x[0] in 'CE' for x in q),(t,[x for x in q if len(x)!=3])
        h='Treino Certo ou Errado' if not t.startswith('Simulado') else 'Julgue os itens'
        n=0;it=[]
        for x in tr:
            if isinstance(x,str):it.append(f'<div class="item"><div class="texto-base" style="margin:0;flex:1"><p>{il(x)}</p></div></div>');continue
            n+=1;it.append(f'<div class="item"><span class="n">{n}</span><div>{il(x[1])}</div><span class="ce">C<span></span> E<span></span></span></div>')
        o.append(f'<div class="treino"><h2>{h}</h2>\n'+'\n'.join(it)+'\n<div class="gab"><b class="t">GABARITO COMENTADO</b>\n'+'\n'.join(f'<p><span class="{g}">{n} {g}</span> {il(c)}</p>' for n,(g,a,c) in enumerate(q,1))+'</div>\n</div>')
    caps.append((t,sub,'\n'.join(o),len(q)))
s='<div class="sumario">\n<h1>SUMÁRIO</h1><div class="faixa"></div>\n<ol>\n'+'\n'.join(f'<li><span class="n">{i:02d}</span><div>{t}<small>{b}</small></div></li>' for i,(t,b,_,_) in enumerate(caps))+'''
</ol>
<div class="apresenta"><b class="t">COMO USAR ESTA APOSTILA</b>
'''+(sys.argv[3] if len(sys.argv)>3 else '')+'''</div>
</div>

'''
for i,(t,b,h,_) in enumerate(caps):
    s+=f'<!-- ===================== CAP {i} ===================== -->\n<section class="cap">\n<div class="cap-topo"><span class="num">CAPÍTULO {i:02d}</span><h1>{t}</h1><p>{b}</p>{Q}</div>\n\n{h}\n</section>\n\n'
s+='<div class="final"><h1>BOA PROVA NO PAS!</h1><p>Releia os quadros <strong>Olho no PAS</strong> na véspera.<br>Cálculo de Balada · Prof. Fillipe · @calculodebalada</p></div>\n'
open(sys.argv[2],'w',encoding='utf-8').write(s)
print(len(caps),'capítulos;',sum(c[3] for c in caps),'itens de treino')
