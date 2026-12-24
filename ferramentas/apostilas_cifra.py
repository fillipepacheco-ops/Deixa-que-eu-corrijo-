#!/usr/bin/env python3
"""Fecha e abre as apostilas (AES-256-GCM, IV de 12 bytes na frente), no formato que leitor.js lê.
O repositório é público: só os .bin entram no commit. Os .html abertos ficam só na máquina (.gitignore).

Uso: APOSTILA_CHAVE=<base64> python3 ferramentas/apostilas_cifra.py abrir pas1     (gera livros/*.html e fontes/*.html da etapa)
     APOSTILA_CHAVE=<base64> python3 ferramentas/apostilas_cifra.py fechar pas1    (gera os .bin dos que mudaram)
A chave de cada etapa está em public.apostila_chaves (Supabase). Nunca grave a chave no repositório."""
import os,sys,glob,base64
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
R=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..');acao,etapa=sys.argv[1:3]
if acao not in('abrir','fechar') or etapa not in('pas1','pas2','pas3'):sys.exit(__doc__)
k=AESGCM(base64.b64decode(os.environ['APOSTILA_CHAVE']));le=lambda p:open(p,'rb').read();abre=lambda b:k.decrypt(b[:12],b[12:],None);n=0
for pasta in('livros','fontes'):
    for p in sorted(glob.glob(f'{R}/{pasta}/{etapa}-*'+('.bin' if acao=='abrir' else '.html'))):
        s=p[:-4]+'.html' if acao=='abrir' else p[:-5]+'.bin'
        if acao=='abrir':d=abre(le(p))
        else:
            h=le(p)
            if os.path.exists(s) and abre(le(s))==h:continue
            iv=os.urandom(12);d=iv+k.encrypt(iv,h,None)
        open(s,'wb').write(d);n+=1;print(os.path.relpath(s,R))
print(n,'arquivo(s)')
