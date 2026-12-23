# trilha "mosteiro": bordão em ré, harpa e coro sintético em modo dórico (original) + exemplos cantados (DEMO) + efeitos + voz com ducking
import json, sys, numpy as np, wave
from scipy.signal import lfilter
from scipy.ndimage import uniform_filter1d
from scipy.signal import fftconvolve
from captions import DEMO
SR = 44100; TLF = sys.argv[1] if len(sys.argv) > 1 else 'timeline.json'; OUTF = sys.argv[2] if len(sys.argv) > 2 else 'audio.wav'
tl = json.load(open(TLF)); TOT = tl['total']; N = int(TOT * SR) + SR; rng = np.random.RandomState(0)
lp = lambda x, a: lfilter([a], [1, a - 1], x); mf = lambda m: 440 * 2 ** ((m - 69) / 12); BEAT = 60 / 66; BAR = 4 * BEAT; nb = int(BAR * SR)
CH = [(50, [57, 62, 64, 69]), (50, [57, 60, 65, 69]), (50, [55, 62, 67, 71]), (50, [57, 62, 65, 69])]
def add(b, x, pos):
    i = int(pos)
    if i < 0: x = x[-i:]; i = 0
    if i < len(b): j = min(len(b), i + len(x)); b[i:j] += x[:j - i]
def saw(f, n): t = np.arange(n) / SR; return 2 * ((t * f) % 1) - 1
def pluck(f, d=.6): t = np.arange(int(d * SR)) / SR; return (np.sin(2 * np.pi * f * t) + .3 * np.sin(4 * np.pi * f * t) * np.exp(-t * 9) + .12 * np.sin(6 * np.pi * f * t) * np.exp(-t * 14)) * np.exp(-t * 6) * np.minimum(1, t / .004)
def kick(): t = np.arange(int(.35 * SR)) / SR; return np.sin(2 * np.pi * np.cumsum(46 + 80 * np.exp(-t * 32)) / SR) * np.exp(-t * 9)
def hat(): n = int(.05 * SR); x = rng.randn(n); return (x - lp(x, .5)) * np.exp(-np.arange(n) / SR * 90)
def canto(voz, vozes=5, g=1.0, dur_extra=.5, oit=0, seed=1):
    """vogal 'a' cantada: soma de harmônicos com formantes, ligadura entre as notas e vibrato"""
    r = np.random.RandomState(seed); D_ = sum(q for _, q in voz) + dur_extra; n = int(D_ * SR); t = np.arange(n) / SR; f = np.zeros(n); p = 0; am = np.ones(n)
    for m, q in voz: a, b = int(p * SR), n; f[a:b] = mf(m + oit); p += q
    p = 0
    for m, q in voz: a = int(p * SR); L_ = min(int(.05 * SR), n - a); am[a:a + L_] *= .80 + .20 * np.linspace(0, 1, L_); p += q
    k = int(.07 * SR); f = np.exp(uniform_filter1d(np.log(f), k, mode='nearest')); am = uniform_filter1d(am, int(.02 * SR), mode='nearest'); am *= np.minimum(1, t / .12) * np.clip((D_ - t) / (dur_extra + .15), 0, 1); o = np.zeros(n)
    for v in range(vozes):
        det = 2 ** (r.uniform(-9, 9) / 1200); vib = 1 + .006 * np.minimum(1, t / .6) * np.sin(2 * np.pi * (5.1 + r.uniform(-.4, .4)) * t + r.uniform(0, 6)); ff = f * det * vib; ph = 2 * np.pi * np.cumsum(ff) / SR + r.uniform(0, 6); x = np.zeros(n)
        for h in range(1, 15):
            fh = ff * h; e = sum(q * np.exp(-((fh - c) / w) ** 2) for c, w, q in ((820, 170, 1), (1250, 190, .6), (2850, 300, .22), (3700, 380, .10))) + .35 / h ** 1.3; x += e * np.sin(h * ph) * (fh < 9000)
        s_ = int(r.uniform(0, .03) * SR); o[s_:] += x[:n - s_]
    o *= am; ir = rng.randn(int(2.0 * SR)) * np.exp(-np.arange(int(2.0 * SR)) / SR * 3.2); ir = lp(ir, .35); rv = fftconvolve(o, ir)[:n + int(1.2 * SR)]; rv *= np.minimum(1, (len(rv) - np.arange(len(rv))) / (.8 * SR)); o = np.pad(o, (0, len(rv) - n)); o = o / np.abs(o).max() + .42 * rv / np.abs(rv).max(); return o / np.abs(o).max() * g
def bar(ci, lv):
    r, Tn = CH[ci]; b = np.zeros(nb + 2 * SR); x = np.arange(nb) / SR; e = np.minimum(1, np.arange(nb) / (.5 * SR)) * np.minimum(1, (nb - np.arange(nb)) / (.5 * SR))
    b[:nb] += (np.sin(2 * np.pi * mf(38) * x) * .075 + lp(lp(saw(mf(38), nb) + saw(mf(45) * 1.001, nb), .03), .03) * .10) * (.75 + .25 * e)
    b[:nb] += lp(lp(sum(saw(mf(m) * d, nb) for m in Tn for d in (.997, 1.003)), .04), .04) * .040 * e
    if lv:
        P_ = [0, 2, 1, 3, 2, 3, 1, 2]
        for k in range(8): p = pluck(mf(Tn[P_[k]] + 12), 1.6); add(b, p * (.050 if lv == 1 else .075), k * BEAT / 2 * SR); add(b, p * .018, (k * BEAT / 2 + BEAT * .75) * SR)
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
def vento(a, b, g):
    n = int((b - a) * SR); t = np.arange(n) / SR; x = rng.randn(n); o = np.zeros(n); B = SR // 4
    for s in range(0, n, B): o[s:s + B] = lp(x[s:s + B], .03 + .05 * (1 + np.sin(s / SR * 1.7)))
    o = uniform_filter1d(o, 30); add(sfx, o / np.abs(o).max() * g * np.minimum(1, t / 1.2) * np.minimum(1, (b - a - t) / 1.2), a * SR)
def sino(at, f=440, g=.14):
    n = int(3.5 * SR); t = np.arange(n) / SR; add(sfx, sum(q * np.sin(2 * np.pi * f * r * t) * np.exp(-t * d) for r, q, d in ((.5, .5, .9), (1, 1, 1.3), (1.2, .5, 1.8), (1.5, .35, 2.2), (2, .4, 2.6), (2.67, .2, 4))) * np.minimum(1, t / .003) * g, at * SR)
for o in tl['offs'][1:]: whoosh(o)
D = dict(zip(tl['keys'], zip(tl['offs'], tl['durs']))); VO = {p: g for g, p in tl['voice']}
coroI = [(62, 1.2), (69, 1.4), (67, .7), (69, .7), (72, .9), (69, 1.2), (65, .7), (64, .7), (62, 1.8)]
sino(.5, 392, .16)
if TLF[0] == 'v': vento(VO['curta_7'] - .3, VO['curta_9'] - .6, .10)
else:
    add(sfx, canto(coroI, 5, .20), 1.0 * SR); vento(VO['f2_3'] - .3, VO['f2_4'] - .5, .11); vento(VO['f2_4'] + 5.5, VO['f2_5'] - .5, .11); add(sfx, canto(coroI[:6], 5, .16), (VO['par_0'] + 5) * SR)
for k, o in zip(tl['keys'], tl['offs']):
    if k[0] == 'f' and k[1:].isdigit(): sino(o + .45, (294, 330, 349, 392, 440, 294 * 1.5)[int(k[1:]) - 1], .15)
for st, th, rv, ok, base in tl.get('quizmarks', []):
    b = base + st + th
    for s in range(5): tone(b - 1 - s, 1800, .04, .08, 80)
    if ok: tone(b, 880, .6, .22); tone(b + .12, 1320, .8, .22)
    else: tone(b, 140, .5, .25, 4, True); tone(b + .02, 147, .5, .2, 4, True)
vo, act = np.zeros(N), np.zeros(N)
for g0, p in tl['voice']: w = wave.open(f'voz/{p}.wav'); x = np.frombuffer(w.readframes(w.getnframes()), np.int16) / 32768.; i = int(g0 * SR); j = min(N, i + len(x)); vo[i:j] += x[:j - i]; act[i:j] = 1
vo = vo / np.abs(vo).max() * .95
dm = np.zeros(N)
for a, n_ in tl.get('demo', []):
    for j, v in enumerate(DEMO[n_]): add(dm, canto(v, 5 if n_ != 'poli' else 4, .55 if n_ != 'poli' else .40, seed=j + 1), a * SR)
    act[int(a * SR):int((a + max(sum(q for _, q in v) for v in DEMO[n_])) * SR)] = 1
k = int(.35 * SR); duck = np.clip(np.maximum(uniform_filter1d(act, k), uniform_filter1d(np.roll(act, -k // 2), k)), 0, 1)
m = mus * .8 * (1 - .74 * duck) + sfx * (1 - .5 * duck) + vo + dm; t = np.arange(N) / SR; m *= np.minimum(1, t) * np.clip((TOT - t) / 2, 0, 1); m = np.tanh(m * 1.05); m = m / np.abs(m).max() * .92
pcm = (np.stack([m, np.roll(m, 90) * .3 + m * .7], 1)[:int(TOT * SR)] * 32767).astype(np.int16)
with wave.open(OUTF, 'wb') as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.tobytes())
print('ok', TOT)
