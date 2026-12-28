#!/usr/bin/env python3
"""Cifra e decifra os arquivos da área SEDF (AES-256-GCM, IV de 12 bytes na frente, gzip), no formato que sedf.js lê.
Uso: SEDF_CHAVE=<base64> python3 ferramentas/sedf_cifra.py abrir plano saida.json | fechar plano entrada.json
A chave está em public.sedf_acesso. Nunca grave a chave nem o JSON aberto no repositório, que é público."""
import os,sys,gzip,base64
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
k=AESGCM(base64.b64decode(os.environ['SEDF_CHAVE']));acao,nome,arq=sys.argv[1:];p=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','sedf',nome+'.bin')
if acao=='abrir':b=open(p,'rb').read();open(arq,'wb').write(gzip.decompress(k.decrypt(b[:12],b[12:],None)))
else:iv=os.urandom(12);open(p,'wb').write(iv+k.encrypt(iv,gzip.compress(open(arq,'rb').read(),9),None))
