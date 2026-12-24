"""Mede se uma questão usa termo técnico que a apostila ainda não apresentou até o capítulo do bloco.
faltas(st, op, contexto, texto_lido) -> lista de termos. O plano só aceita questão com no máximo 1 (ver gerar.py)."""
import re,html,json,unicodedata,collections
PARE='para como mais pela pelo pelos pelas esta este essa esse isso isto item itens certo errado quando onde qual quais seus suas deve devem pode podem entre sobre todos todas cada mesmo ainda apenas somente também está são trouxe tenham suponha exista satisfaz satisfazem caiam estará haveria existe'.split()
def base(s):
    s=unicodedata.normalize('NFD',s.lower());return ''.join(c for c in s if unicodedata.category(c)!='Mn')
def toks(s): return [w[:6] for w in re.findall(r'[a-z]{4,}',base(s))]
S={x for w in PARE for x in toks(w)}
def limpa(h): return html.unescape(re.sub(r'<[^>]+>','',re.sub(r'</(p|h\d|li|tr|t[dh]|div)>|<br>',' ',re.sub(r'<svg.*?</svg>|<div class="box bq".*?(?=<div class="box|</section>|$)','',h,flags=re.S))))
def palavras(s):
    o={}
    for w in re.findall(r'[A-Za-zÀ-ÿ]{4,}',re.sub(r'\\\w+','',s or '')):
        t=toks(w)
        if t:o.setdefault(t[0],w.lower())
    return o
class Medidor:
    def __init__(s,bancos):
        s.d=collections.defaultdict(collections.Counter)
        for q in bancos:
            for w in palavras(q.get('st')):s.d[w][q.get('d') or q.get('area')]+=1
    def tecnico(s,w):
        c=s.d[w];n=sum(c.values());m=c.most_common(1)[0][1] if c else 0
        return len(c)<=3 or (m/n>.55 and n-m<=12)
    def faltas(s,st,op,ctx,lido):
        a=toks(lido);tem=set(a)|{w[:5] for w in a}|set(toks(ctx or ''))
        return [v for k,v in palavras((st or '')+' '+' '.join(map(str,op or []))).items() if k not in S and s.tecnico(k) and k not in tem and k[:5] not in tem]
