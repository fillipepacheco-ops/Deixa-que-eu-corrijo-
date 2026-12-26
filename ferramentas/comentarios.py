#!/usr/bin/env python3
"""Resolução comentada das questões. Junta os textos e fecha com a chave da etapa (repositório público: só o .bin entra).

Uso: APOSTILA_CHAVE=<base64> python3 ferramentas/comentarios.py fechar pas1 <pasta com .txt>   (acrescenta/atualiza em comentarios/pas1.bin)
     APOSTILA_CHAVE=<base64> python3 ferramentas/comentarios.py abrir pas1 saida.json

Um item por linha nos .txt:  id || passo 1 // passo 2 // ... || jeito mais fácil || cuidado (opcional)
Notação do app (função fmt): \\frac{a}{b}, √3, √(a² + b²), ^{2}, _{1}, **negrito**. Certo/Errado: o último passo termina com **Certo.** ou **Errado.**
No .bin da etapa entram também questões de outras provas (ENEM, UnB) que aparecem nas apostilas daquela etapa."""
import os,sys,glob,json,base64
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
R=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..');acao,etapa,arg=sys.argv[1:4]
k=AESGCM(base64.b64decode(os.environ['APOSTILA_CHAVE']));B=f'{R}/comentarios/{etapa}.bin'
D={}
if os.path.exists(B):
    b=open(B,'rb').read();D=json.loads(k.decrypt(b[:12],b[12:],None))
if acao=='abrir':json.dump(D,open(arg,'w',encoding='utf-8'),ensure_ascii=False,indent=0);print(len(D),'comentários');sys.exit()
n0=json.dumps(D,sort_keys=True)
for f in sorted(glob.glob(arg+'/*.txt')):
    for l in open(f,encoding='utf-8'):
        if not l.strip():continue
        p=[x.strip() for x in l.strip().split(' || ')]
        if not 3<=len(p)<=4:sys.exit('linha fora do formato: '+l[:60])
        D[p[0]]={'p':[x.strip() for x in p[1].split(' // ')],'a':p[2],**({'c':p[3]} if len(p)>3 else {})}
if json.dumps(D,sort_keys=True)!=n0:
    os.makedirs(os.path.dirname(B),exist_ok=True);iv=os.urandom(12);open(B,'wb').write(iv+k.encrypt(iv,json.dumps(D,ensure_ascii=False,separators=(',',':')).encode(),None))
print(len(D),'comentários em',os.path.relpath(B,R))
