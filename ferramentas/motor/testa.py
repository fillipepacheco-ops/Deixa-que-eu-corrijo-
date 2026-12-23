import sys, traceback
from render import *
err=set()
which = map(int, sys.argv[1:]) if len(sys.argv)>1 else range(len(SCENES))
for si in which:
    sc=SCENES[si]; ts=set()
    for s in sc.starts: ts|={s-.09,s,s+.3}
    t=0
    while t<sc.dur: ts.add(t); t+=.7
    for t in sorted(ts):
        try: frame(si,max(0,t))
        except Exception as e:
            i=max([k for k,x in enumerate(sc.starts) if x-.1<=t] or [0]); m=(sc.key,i,repr(e)[:260])
            if m not in err: err.add(m); print(m, traceback.extract_tb(e.__traceback__)[-1].lineno if 0 else [f.name for f in traceback.extract_tb(e.__traceback__)][-3:])
print('fim',len(err))
