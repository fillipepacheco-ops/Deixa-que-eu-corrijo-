# acha texto que o corte lateral do vídeo vertical esconderia (fora de x = 84..1836) no resumo
import engine as E
_last=['']; _t=E.txt; bad={}
def txt(s,*a,**k): _last[0]=s; return _t(s,*a,**k)
E.txt=txt; _b=E.blit
def blit(fr,spr,x,y,alpha=1.0,anchor='c',scale=1.0):
    if fr.shape[1]==1920 and _last[0]:
        w=spr.shape[1]*scale; x0=x-w/2 if anchor[0]=='c' else x-w if anchor[0]=='r' else x
        if (x0<84 or x0+w>1836) and alpha>.5: bad.setdefault((cap[0],_last[0]),(int(x0),int(x0+w)))
    _last[0]=''; return _b(fr,spr,x,y,alpha,anchor,scale)
E.blit=blit; cap=[0]
from curta import *
for i,x in enumerate(CS.starts):
    e=(CS.starts[i+1] if i+1<len(CS.starts) else CS.dur)-.5; cap[0]=i; t=x
    while t<e:
        if not any(abs(t-q)<.2 for q in CS.starts[1:]): CS.vis(background().copy(),t,CS)
        t+=.6
for k,v in bad.items(): print(k,v)
print('bordas',len(bad))
