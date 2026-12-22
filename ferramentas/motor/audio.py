# trilha "céu carregado": arpejo leve em Ré menor, 92 BPM + efeitos + voz com ducking
import json, sys, numpy as np, wave
from scipy.signal import lfilter
from scipy.ndimage import uniform_filter1d
SR = 44100; TLF = sys.argv[1] if len(sys.argv) > 1 else 'timeline.json'; OUTF = sys.argv[2] if len(sys.argv) > 2 else 'audio.wav'
tl = json.load(open(TLF)); TOT = tl['total']; N = int(TOT * SR) + SR; rng = np.random.RandomState(0)
lp = lambda x, a: lfilter([a], [1, a - 1], x); mf = lambda m: 440 * 2 ** ((m - 69) / 12); BEAT = 60 / 92; BAR = 4 * BEAT; nb = int(BAR * SR)
CH = [(50, [57, 62, 65, 69]), (46, [58, 62, 65, 70]), (41, [57, 60, 65, 69]), (48, [55, 60, 64, 67])]
def add(b, x, pos):
    i = int(pos)
    if i < 0: x = x[-i:]; i = 0
    if i < len(b): j = min(len(b), i + len(x)); b[i:j] += x[:j - i]
def saw(f, n): t = np.arange(n) / SR; return 2 * ((t * f) % 1) - 1
def pluck(f, d=.6): t = np.arange(int(d * SR)) / SR; return (np.sin(2 * np.pi * f * t) + .3 * np.sin(4 * np.pi * f * t) * np.exp(-t * 9) + .12 * np.sin(6 * np.pi * f * t) * np.exp(-t * 14)) * np.exp(-t * 6) * np.minimum(1, t / .004)
def kick(): t = np.arange(int(.35 * SR)) / SR; return np.sin(2 * np.pi * np.cumsum(46 + 80 * np.exp(-t * 32)) / SR) * np.exp(-t * 9)
def hat(): n = int(.05 * SR); x = rng.randn(n); return (x - lp(x, .5)) * np.exp(-np.arange(n) / SR * 90)
K, HT = kick(), hat()
def bar(ci, lv):
    r, Tn = CH[ci]; b = np.zeros(nb + SR); e = np.minimum(1, np.arange(nb) / (.3 * SR)) * np.minimum(1, (nb - np.arange(nb)) / (.25 * SR))
    b[:nb] += lp(lp(sum(saw(mf(m) * d, nb) for m in Tn for d in (.997, 1.003)), .05), .05) * .05 * e; b[:nb] += np.sin(2 * np.pi * mf(r - 12) * np.arange(nb) / SR) * .09 * e
    if lv:
        A = [0, 1, 2, 3, 2, 1, 2, 1]
        for k in range(8 if lv == 1 else 16):
            st = BEAT / 2 if lv == 1 else BEAT / 4; p = pluck(mf(Tn[A[k % 8]] + 12)) * (.045 if lv == 1 else .06); add(b, p, k * st * SR); add(b, p * .35, (k * st + BEAT * .75) * SR)
        for k in range(4 if lv > 1 else 2): add(b, K * (.4 if lv > 1 else .22), k * (1 if lv > 1 else 2) * BEAT * SR)
        for k in range(8): add(b, HT * (.05 if lv > 1 else .025), (k + .5) * BEAT / 2 * SR)
    return b
def level(t):
    for o, k, d in zip(tl['offs'], tl['keys'], tl['durs']):
        if o <= t < o + d: return 2 if k in ('intro', 'out', 'cta', 'hook') else (0 if t - o > 6 or TLF[0] == 'v' else 1) if k == 'quiz' else 1
    return 2
cache = {}; mus = np.zeros(N + 2 * SR)
for i in range(int(TOT / BAR) + 1):
    key = (i % 4, level(i * BAR + .01))
    if key not in cache: cache[key] = bar(*key)
    add(mus, cache[key], i * BAR * SR)
mus = mus[:N]; sfx = np.zeros(N)
def whoosh(at, dur=.8, g=.28):
    n = int(dur * SR); t = np.arange(n) / SR; x = rng.randn(n); o = np.zeros(n)
    for s in range(8): sl = slice(s * n // 8, (s + 1) * n // 8); o[sl] = lp(x[sl], .03 + .5 * np.sin(np.pi * (s + .5) / 8) ** 2)
    add(sfx, o * np.sin(np.pi * t / dur) ** 2 * g * 2, (at - dur / 2) * SR)
def tone(at, f, dur, g, dec=8, sq=False): t = np.arange(int(dur * SR)) / SR; s = lp(saw(f, len(t)), .3) if sq else np.sin(2 * np.pi * f * t); add(sfx, s * np.exp(-t * dec) * np.minimum(1, t / .004) * g, at * SR)
def chuva(a, b, g):   # ruído de chuva nas cenas de tempestade
    n = int((b - a) * SR); x = rng.randn(n); x = lp(x, .35) - lp(x, .04); t = np.arange(n) / SR; add(sfx, x * g * np.minimum(1, t / 1.2) * np.minimum(1, (b - a - t) / 1.2), a * SR)
def trovao(at, g=.5): n = int(2.6 * SR); t = np.arange(n) / SR; x = lp(lp(rng.randn(n), .02), .03); add(sfx, x / np.abs(x).max() * g * np.exp(-t * 1.6) * np.minimum(1, t / .05), at * SR)
for o in tl['offs'][1:]: whoosh(o)
D = dict(zip(tl['keys'], zip(tl['offs'], tl['durs']))); VO = {p: g for g, p in tl['voice']}
if TLF[0] == 'v': chuva(0, 9.2, .10); chuva(VO['curta_7'], VO['curta_8'] - .4, .09)
else: chuva(0, 14, .13); trovao(2.2); trovao(6.4, .35); chuva(14.4, VO['par_2'] - .3, .10); chuva(VO['f3_1'], VO['f3_2'] - .4, .10); chuva(VO['f3_3'], VO['f3_4'] - .4, .09); chuva(VO['conc_1'], VO['conc_2'] - .4, .07)
for k, o in zip(tl['keys'], tl['offs']):
    if k[0] == 'f' and k[1:].isdigit(): [tone(o + .45 + .22 * j, f, .35, .13, 7) for j, f in enumerate((988, 784, 988, 784))]   # "alerta no celular"
for st, th, rv, ok, base in tl.get('quizmarks', []):
    b = base + st + th
    for s in range(5): tone(b - 1 - s, 1800, .04, .08, 80)
    if ok: tone(b, 880, .6, .22); tone(b + .12, 1320, .8, .22)
    else: tone(b, 140, .5, .25, 4, True); tone(b + .02, 147, .5, .2, 4, True)
vo, act = np.zeros(N), np.zeros(N)
for g0, p in tl['voice']: w = wave.open(f'voz/{p}.wav'); x = np.frombuffer(w.readframes(w.getnframes()), np.int16) / 32768.; i = int(g0 * SR); j = min(N, i + len(x)); vo[i:j] += x[:j - i]; act[i:j] = 1
vo = vo / np.abs(vo).max() * .95; k = int(.35 * SR); duck = np.clip(np.maximum(uniform_filter1d(act, k), uniform_filter1d(np.roll(act, -k // 2), k)), 0, 1)
m = mus * .8 * (1 - .74 * duck) + sfx * (1 - .5 * duck) + vo; t = np.arange(N) / SR; m *= np.minimum(1, t) * np.clip((TOT - t) / 2, 0, 1); m = np.tanh(m * 1.05); m = m / np.abs(m).max() * .92
pcm = (np.stack([m, np.roll(m, 90) * .3 + m * .7], 1)[:int(TOT * SR)] * 32767).astype(np.int16)
with wave.open(OUTF, 'wb') as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.tobytes())
print('ok', TOT)
