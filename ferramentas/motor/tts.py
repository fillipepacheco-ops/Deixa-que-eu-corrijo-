import ssl, asyncio, json, os, subprocess, sys
import edge_tts, edge_tts.communicate as c
c.SSL_CTX = ssl.create_default_context(cafile='/root/.ccr/ca-bundle.crt')
from captions import *
VOICE = 'pt-BR-AntonioNeural'
os.makedirs('voz', exist_ok=True)
def clean(s): return s.replace('*', '')
# nomes com pronúncia própria: só a voz muda; legenda, karaokê e .srt ficam com a grafia certa (trocar por obra)
FALA = {'Gentileschi': 'Gentilésqui', 'Caravaggio': 'Caravádjo', 'Uffizi': 'Ufítsi', 'Orazio': 'Orátsio', 'Olympe de Gouges': 'Olampe de Guge'}
def som(s):
    for a, b in FALA.items(): s = s.replace(a, b)
    return s
def volta(w):
    for a, b in FALA.items():
        for x, y in zip(a.split(), b.split()):
            if x != y: w = w.replace(y, x)
    return w
units = {'intro': INTRO_VOICE, 'quiz_intro': QUIZ_INTRO, 'out': OUT_VOICE, 'cq': clean(CURTA_QUIZ_INTRO)}
for k, caps in CAPS.items():
    for i, s in enumerate(caps): units[f'{k}_{i}'] = clean(s)
for i, (q, ok, w) in enumerate(QUIZ):
    units[f'q{i}'] = clean(q); units[f'a{i}'] = ('Certo. ' if ok else 'Errado. ') + clean(w)
for i, (_, s) in enumerate(CURTA): units[f'curta_{i}'] = clean(s)
for i, s in enumerate(CURTA_CTA): units[f'ccta{i}'] = clean(s)
units['cctatk'] = clean(CURTA_CTA_TIKTOK)
old = json.load(open('voz/units.json')) if os.path.exists('voz/units.json') else {}
async def one(key, text, sem):
    wav = f'voz/{key}.wav'
    if os.path.exists(wav) and old.get(key, text) == text: return
    async with sem:
        for attempt in range(8):
            try:
                com = edge_tts.Communicate(som(text), VOICE, rate='+0%', pitch='+0Hz', boundary='WordBoundary')
                audio = bytearray(); words = []
                async for ch in com.stream():
                    if ch['type'] == 'audio': audio += ch['data']
                    elif ch['type'] == 'WordBoundary': words.append({'w': volta(ch['text']), 't': ch['offset'] / 1e7, 'd': ch['duration'] / 1e7})
                open(f'voz/{key}.mp3', 'wb').write(audio)
                json.dump(words, open(f'voz/{key}.json', 'w'), ensure_ascii=False)
                subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', f'voz/{key}.mp3', '-ar', '44100', '-ac', '1', wav], check=True)
                return
            except Exception as e:
                print('retry', key, repr(e)[:90], file=sys.stderr); await asyncio.sleep(2 + attempt * 2)
        raise RuntimeError(key)
async def main():
    sem = asyncio.Semaphore(6)
    await asyncio.gather(*[one(k, t, sem) for k, t in units.items()])
    json.dump(units, open('voz/units.json', 'w'), ensure_ascii=False, indent=1)
    import wave
    d = lambda k: (lambda w: w.getnframes() / w.getframerate())(wave.open(f'voz/{k}.wav'))
    L = sum(d(k) + .55 for k in units if k.split('_')[0] in CAPS) + 11 * 2; q = sum(d(f'q{i}') + d(f'a{i}') + 8 for i in range(6))
    print('ok', len(units), 'longo ~', round((L + q + d('intro') + d('out') + 20) / 60, 2), 'curta fala', round(sum(d(f'curta_{i}') + .4 for i in range(len(CURTA)))))
asyncio.run(main())
