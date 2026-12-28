# folha com 0,9 s depois do início de cada fala: acha cena que começa vazia
from render import *
S=[]
for si,sc in enumerate(SCENES):
    for s in sc.starts: S.append(frame(si,s+.9))
S+=[frame(0,t) for t in (.8,3,8,13)]; q=[s.key for s in SCENES].index('quiz'); o=q+1
S+=[frame(q,t) for t in (3,QPLAN[0][0]+4,QPLAN[0][0]+QPLAN[0][1]+4,QPLAN[3][0]+QPLAN[3][1]+5)]+[frame(o,t) for t in (4,20,SCENES[o].dur-14,SCENES[o].dur-9,SCENES[o].dur-3)]
S+=[frame(5,SCENES[5].starts[1]+0)] if 0 else []
sheet(S,'/tmp/ini.jpg',9,(426,240)); print(len(S))
