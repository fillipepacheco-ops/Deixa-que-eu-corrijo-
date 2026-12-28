# aprof.py patch.txt fonte1 fonte2...  -> insere texto nas fontes
# %% capítulo | > título de seção: insere logo depois do "## título" | > CASO: antes das pegadinhas | > FIM: questões no fim do capítulo
import sys,re
P=open(sys.argv[1]).read();F={f:open(f).read() for f in sys.argv[2:]}
for bl in re.split(r'^%% ',P,flags=re.M)[1:]:
    cap,_,corpo=bl.partition('\n');cap=cap.strip();f=[k for k,s in F.items() if f'\n@{cap}|' in '\n'+s];assert len(f)==1,cap
    s=F[f[0]];i=('\n'+s).index(f'\n@{cap}|');j=s.find('\n@',i+1);j=len(s) if j<0 else j;c=s[i:j]
    for p in re.split(r'^> ',corpo,flags=re.M)[1:]:
        k,_,t=p.partition('\n');k=k.strip();t=t.strip('\n')
        if k=='CASO':
            if '\n>pega|PEGADINHAS|' not in c:
                q=c.index('\n?');c=c[:q]+'\n'+t+c[q:];continue
            assert c.count('\n>pega|PEGADINHAS|')==1,(cap,k);c=c.replace('\n>pega|PEGADINHAS|','\n'+t+'\n>pega|PEGADINHAS|')
        elif k=='FIM':c=c.rstrip('\n')+'\n'+t+'\n'
        else:
            assert c.count('\n## '+k+'\n')==1,(cap,k);c=c.replace('\n## '+k+'\n','\n## '+k+'\n'+t+'\n')
    F[f[0]]=s[:i]+c+s[j:]
for k,s in F.items():open(k,'w').write(s)
