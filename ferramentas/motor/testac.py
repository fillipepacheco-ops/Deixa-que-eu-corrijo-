from horizontal import *
import vertical as VT
err=set(); t=0
while t<VTOT:
    try: hframe(t)
    except Exception as e:
        m=repr(e)[:200]
        if m not in err: err.add(m); print(round(t,1),cap_at(t),m)
    t+=.35
for x in CS.starts:
    for d in (-.14,-.05,.02,.3): hframe(max(0,x+d))
S=[]
for i,x in enumerate(CS.starts): e=(CS.starts[i+1] if i+1<len(CS.starts) else CS.dur)-.6; S+=[hframe(x+(e-x)*.45),hframe(e)]
for s in SEGS[1:]: S+=[hframe(s['start']+s['dur']*.8)]
sheet(S,'/tmp/sheet_c.jpg')
V=[vframe(CS.starts[min(i,len(CS.starts)-1)]+3) for i in (0,3,5,9,10,13)]+[vframe(SEGS[2]['start']+SEGS[2]['dur']-3),vframe(SEGS[-1]['start']+2)]
sheet(V,'/tmp/sheet_v.jpg',8,(270,480)); print('fim',len(err))
