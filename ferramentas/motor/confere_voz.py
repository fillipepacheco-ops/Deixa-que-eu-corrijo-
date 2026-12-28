import subprocess, numpy as np, json, re, sys, unicodedata
from faster_whisper import WhisperModel
m=WhisperModel('small',device='cpu',compute_type='int8',cpu_threads=1)
N=lambda s: re.findall(r'[a-z0-9]+',unicodedata.normalize('NFD',s.lower()).encode('ascii','ignore').decode())
U=json.load(open('voz/units.json'))
for f,tl in (('audio.wav','timeline.json'),('vaudio.wav','vtimeline.json')):
    a=np.frombuffer(subprocess.run(['ffmpeg','-loglevel','error','-i',f,'-ar','16000','-ac','1','-f','f32le','-'],capture_output=True).stdout,np.float32)
    seg,_=m.transcribe(a,language='pt',beam_size=1,condition_on_previous_text=False); got=set(); S=[]
    for s in seg: S.append((s.start,s.text)); 
    for t,k in json.load(open(tl))['voice']:
        d=max(1,len(U[k])/14); w=set(N(' '.join(x for a0,x in S if t-9<a0<t+d+9))); q=[z for z in N(U[k]) if len(z)>3]; r=sum(z in w for z in q)/max(1,len(q))
        if r<.72: print(f,k,round(t),round(r,2),[z for z in q if z not in w])
    print(f,'ok',len(S))
