# trilha original "órbita, menor e aberta": dedilhado, flauta e pulso + tremor, rocha quebrando, escavadeira + voz com ducking
import unicodedata, json, sys, math, numpy as np, wave
from scipy.signal import lfilter
from scipy.ndimage import uniform_filter1d
from scipy.signal import fftconvolve
from captions import DEMO, ddur
SR = 44100; TLF = sys.argv[1] if len(sys.argv) > 1 else 'timeline.json'; OUTF = sys.argv[2] if len(sys.argv) > 2 else 'audio.wav'
tl = json.load(open(TLF)); TOT = tl['total']; N = int(TOT * SR) + SR; rng = np.random.RandomState(0)
lp = lambda x, a: lfilter([a], [1, a - 1], x); mf = lambda m: 440 * 2 ** ((m - 69) / 12); BEAT = 60 / 96; BAR = 6 * BEAT; nb = int(BAR * SR)
CH = [(45, [57, 60, 64]), (40, [56, 59, 64]), (45, [57, 60, 64]), (38, [57, 62, 65]), (45, [57, 60, 64]), (47, [59, 62, 65]), (40, [56, 62, 64]), (45, [57, 60, 64])]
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
def _reverb(o, g=.34, rt=1.7):
    ir = rng.randn(int(rt * SR)) * np.exp(-np.arange(int(rt * SR)) / SR * 6.9 / rt); ir = lp(ir, .4); rv = fftconvolve(o, ir)[:len(o)]; return o + g * rv / max(1e-6, np.abs(rv).max()) * np.abs(o).max()
CORPO = {'violino': ((290, 60, .5), (480, 90, .8), (1100, 300, .5), (2700, 700, .75)), 'viola': ((230, 60, .6), (380, 90, .8), (900, 250, .5), (2000, 600, .45)), 'cello': ((110, 40, .6), (200, 60, .8), (420, 140, .7), (1300, 500, .45)), 'baixo': ((70, 30, .8), (130, 50, .8), (300, 120, .5), (800, 300, .2))}
def corda(notas, q, inst='violino', n=1, seed=1):
    """cordas friccionadas: harmônicos de dente de serra com ressonâncias do corpo, um arco por nota, vibrato e naipe com n músicos"""
    r = np.random.RandomState(seed); L_ = int((sum(d for _, d in notas) * q + .5) * SR); o = np.zeros(L_)
    for v in range(min(n, 7)):
        p = r.uniform(0, .018) if n > 1 else 0; det = 2 ** (r.uniform(-8, 8) / 1200) if n > 1 else 1
        for m, d in notas:
            D_ = d * q
            if m:
                N_ = int((D_ + .10) * SR); t = np.arange(N_) / SR; f0 = mf(m) * det; vb = 1 + .0045 * np.clip((t - .12) / .25, 0, 1) * np.sin(2 * np.pi * (5.4 + r.uniform(-.4, .4)) * t + r.uniform(0, 6)); ph = 2 * np.pi * np.cumsum(f0 * vb) / SR + r.uniform(0, 6); x = np.zeros(N_)
                for h in range(1, 26):
                    fh = f0 * h
                    if fh > 8500: break
                    x += (.22 + sum(g * np.exp(-((fh - c) / w) ** 2) for c, w, g in CORPO[inst])) / h ** .95 * np.sin(h * ph)
                at = min(.055, D_ * .35); e = np.minimum(1, t / at) * (.82 + .18 * np.exp(-t * 7)) * np.clip((D_ + .04 - t) / .09, 0, 1); at2 = rng.randn(N_); at2 = (at2 - lp(at2, .3)) * np.exp(-t * 45) * .05; add(o, (x + at2) * e, p * SR)
            p += D_
    return o / np.abs(o).max()
def cravo(notas, q, seed=1):
    o = np.zeros(int((sum(d for _, d in notas) * q + 1.2) * SR)); p = 0
    for m, d in notas:
        if m:
            t = np.arange(int(1.3 * SR)) / SR; f = mf(m); x = sum(np.sin(2 * np.pi * f * h * t) * np.exp(-t * (2.2 + .55 * h)) * abs(math.sin(math.pi * h * .13)) for h in range(1, 18) if f * h < 11000); x *= np.minimum(1, t / .002) * np.clip((d * q + .12 - t) / .1, 0, 1); add(o, x, p * SR)
        p += d * q
    return o / np.abs(o).max()
# ---- percussão de samba e cordas dedilhadas (sintéticas)
def surdo_(g=1.0): t = np.arange(int(.55 * SR)) / SR; return (np.sin(2 * np.pi * np.cumsum(62 + 46 * np.exp(-t * 26)) / SR) * np.exp(-t * 6.5) + .12 * lp(rng.randn(len(t)), .2) * np.exp(-t * 60)) * g
def pand_(g=1.0): t = np.arange(int(.16 * SR)) / SR; n = rng.randn(len(t)); n = n - lp(n, .55); return (n * np.exp(-t * 34) * .8 + sum(np.sin(2 * np.pi * f * t) for f in (5200, 6850, 8300)) * .10 * np.exp(-t * 22) + (.7 * np.sin(2 * np.pi * 190 * t) * np.exp(-t * 34) if g > .7 else 0)) * g
def tamb_(g=1.0): t = np.arange(int(.12 * SR)) / SR; n = rng.randn(len(t)); return (np.sin(2 * np.pi * np.cumsum(560 + 260 * np.exp(-t * 90)) / SR) * np.exp(-t * 46) + .25 * (n - lp(n, .3)) * np.exp(-t * 90)) * g
def nylon(f, d=.9):
    n = int(d * SR); P_ = max(2, int(SR / f)); b = lp(rng.uniform(-1, 1, P_), .45); x = np.zeros(n); x[:P_] = b - b.mean(); den = np.zeros(P_ + 2); den[0] = 1; den[P_] = -.4985; den[P_ + 1] = -.4985; y = lfilter([1], den, x); t = np.arange(n) / SR; y *= np.minimum(1, (d - t) / .08); return y / max(1e-6, np.abs(y).max())
def atab(f, g=1.0, d=11): t = np.arange(int(.4 * SR)) / SR; return (np.sin(2 * np.pi * np.cumsum(f + f * .7 * np.exp(-t * 45)) / SR) * np.exp(-t * d) + .28 * lp(rng.randn(len(t)), .3) * np.exp(-t * 80)) * g
def agogo_(g=1.0, f=820): t = np.arange(int(.35 * SR)) / SR; return sum(q * np.sin(2 * np.pi * f * r * t) for r, q in ((1, 1), (2.76, .45), (5.4, .2))) * np.exp(-t * 15) * g * .6
def kalimba(m, d=1.2): t = np.arange(int(d * SR)) / SR; f = mf(m); return (np.sin(2 * np.pi * f * t) + .22 * np.sin(2 * np.pi * f * 5.4 * t) * np.exp(-t * 22) + .15 * np.sin(4 * np.pi * f * t) * np.exp(-t * 8)) * np.exp(-t * 4.2) * np.minimum(1, t / .003)
def tum(f=58, g=1.0, d=6): t = np.arange(int(.6 * SR)) / SR; return np.sin(2 * np.pi * np.cumsum(f + 40 * np.exp(-t * 30)) / SR) * np.exp(-t * d) * np.minimum(1, t / .003) * g
def apito(g=1.0): t = np.arange(int(.38 * SR)) / SR; return np.sin(2 * np.pi * 2100 * t) * np.minimum(1, t / .02) * np.clip((.38 - t) / .06, 0, 1) * g * .5
def tic(g=1.0): t = np.arange(int(.07 * SR)) / SR; return (np.sin(2 * np.pi * 2600 * t) + .5 * np.sin(2 * np.pi * 4100 * t)) * np.exp(-t * 95) * g
def passo_(g=1.0): t = np.arange(int(.2 * SR)) / SR; return (np.sin(2 * np.pi * 120 * t) * np.exp(-t * 34) + .7 * lp(rng.randn(len(t)), .25) * np.exp(-t * 42)) * g
def caixa_(g=1.0): t = np.arange(int(.16 * SR)) / SR; n = rng.randn(len(t)); return (.55 * (n - lp(n, .35)) * np.exp(-t * 34) + .5 * np.sin(2 * np.pi * 185 * t) * np.exp(-t * 40)) * g
def xilo_(m, g=1.0): t = np.arange(int(.42 * SR)) / SR; f = mf(m + 12); return (np.sin(2 * np.pi * f * t) * np.exp(-t * 13) + .35 * np.sin(2 * np.pi * 3 * f * t) * np.exp(-t * 28) + .12 * np.sin(2 * np.pi * 6.1 * f * t) * np.exp(-t * 60)) * np.minimum(1, t / .0012) * g
PERC = {'caixa': caixa_, 'apito': apito, 'bumbo': lambda g: tum(56, g, 5), 'tic': tic, 'cora': lambda g: tum(62, g, 11), 'passo': passo_, 'grave': lambda g: atab(82, g, 8), 'agudo': lambda g: atab(168, g, 15), 'agogo': lambda g: agogo_(g, 820 if g > .8 else 1090), 'surdo': surdo_, 'pandeiro': pand_, 'tamborim': tamb_}
def flauta_(notas, q):
    o = np.zeros(int((sum(d for _, d in notas) * q + .6) * SR)); p = 0
    for m, d in notas:
        if m: n = int((d * q + .12) * SR); t = np.arange(n) / SR; f = mf(m) * (1 + .005 * np.minimum(1, t / .4) * np.sin(2 * np.pi * 5.2 * t)); ph = 2 * np.pi * np.cumsum(f) / SR; add(o, (np.sin(ph) + .28 * np.sin(2 * ph) + .08 * np.sin(3 * ph) + .03 * lp(rng.randn(n), .4)) * np.minimum(1, t / .05) * np.clip((d * q + .08 - t) / .1, 0, 1), p * SR)
        p += d * q
    return o / np.abs(o).max()
def metal_(notas, q):
    o = np.zeros(int((sum(d for _, d in notas) * q + .6) * SR)); p = 0
    for m, d in notas:
        if m:
            n = int((d * q + .08) * SR); t = np.arange(n) / SR; ph = 2 * np.pi * np.cumsum(np.full(n, mf(m))) / SR; e = np.minimum(1, t / .035) * np.clip((d * q + .05 - t) / .07, 0, 1); add(o, sum(np.sin(h * ph) / h ** (1.5 - .5 * e) for h in range(1, 14) if mf(m) * h < 9000) * e, p * SR)
        p += d * q
    return o / np.abs(o).max()
def toca(nome):
    q, V = DEMO[nome]; n = int((ddur(nome) + 1.8) * SR); o = np.zeros(n)
    for k, (inst, nm, g, c, notas) in enumerate(V):
        p = 0
        if inst in CORPO: add(o, _reverb(corda(notas, q, inst, nm, k + 1)) * g * .5, 0)
        elif inst == 'violao':
            for m, d in notas:
                if m: add(o, nylon(mf(m), min(2.6, d * q + 1.1)) * g * .5, p * SR); add(o, nylon(mf(m) * 1.003, min(2.2, d * q + .9)) * g * .22, (p + .006) * SR)
                p += d * q
        elif inst == 'corte':
            for m, d in notas:
                if m: n_ = int(.20 * SR); add(o, nylon(mf(m), .9)[:n_] * np.exp(-np.arange(n_) / SR * 11) * np.minimum(1, (n_ - np.arange(n_)) / 900) * g * .7, p * SR)
                p += d * q
        elif inst == 'caixinha':
            for m, d in notas:
                if m: add(o, kalimba(m + 12, 1.6) * g * .6, p * SR)
                p += d * q
        elif inst == 'xilo':
            for m, d in notas:
                if m: add(o, xilo_(m) * g * .6, p * SR)
                p += d * q
        elif inst in ('flauta', 'metal'): add(o, _reverb((flauta_ if inst == 'flauta' else metal_)(notas, q)) * g * .5, 0)
        elif inst in PERC:
            for v, d in notas:
                if v: add(o, PERC[inst](v) * g, p * SR)
                p += d * q
        else:
            fr = []; ini = 0
            for m, d in notas + [(0, 0)]:
                if m: fr.append((m, d * q))
                else:
                    if fr: add(o, canto(fr, nm + 1, 1.0, .35, 0, k + 5) * g, ini * SR)
                    fr = []; ini = p + d * q
                p += d * q
    o = o / np.abs(o).max() * .66; r_ = np.sqrt((o[:int(ddur(nome) * SR)] ** 2).mean()); return o * min(1, .125 / r_)
_NY = {}
def ny(m, d=.9):
    if (m, d) not in _NY: _NY[(m, d)] = nylon(mf(m), d)
    return _NY[(m, d)]
def sopro(m, d, g=1.0): n = int((d + .15) * SR); t = np.arange(n) / SR; f = mf(m) * (1 + .006 * np.minimum(1, t / .5) * np.sin(2 * np.pi * 4.8 * t) - .03 * np.exp(-t * 22)); ph = 2 * np.pi * np.cumsum(f) / SR; x = np.sin(ph) + .22 * np.sin(2 * ph) + .1 * np.sin(3 * ph) + .10 * (lp(rng.randn(n), .3) - lp(rng.randn(n), .05)); return x * np.minimum(1, t / .07) * np.clip((d + .13 - t) / .16, 0, 1) * g
def maraca(g=1.0): t = np.arange(int(.12 * SR)) / SR; n = rng.randn(len(t)); return (n - lp(n, .4)) * np.minimum(1, t / .02) * np.exp(-t * 34) * g
def sistro(g=1.0): t = np.arange(int(.22 * SR)) / SR; n = rng.randn(len(t)); return ((n - lp(n, .5)) * .5 + sum(np.sin(2 * np.pi * f * t) for f in (4300, 5650, 7100)) * .12) * np.minimum(1, t / .012) * np.exp(-t * 20) * g
def orgao(f, n): t = np.arange(n) / SR; return sum(q * np.sin(2 * np.pi * f * h * t + h) for h, q in ((1, 1), (2, .3), (3, .16), (4, .05))) * (1 + .02 * np.sin(2 * np.pi * 4.6 * t))
MEL = [[(0, 76, 2), (2, 72, 1), (3, 69, 2), (5, 71, 1)], [(0, 72, 1), (1, 71, 1), (2, 68, 1), (3, 64, 3)], [(0, 69, 1), (1, 72, 1), (2, 76, 1), (3, 81, 2), (5, 79, 1)], [(0, 77, 3), (3, 74, 1), (4, 77, 1), (5, 81, 1)], [(0, 76, 2), (2, 77, 1), (3, 76, 1), (4, 72, 1), (5, 69, 1)], [(0, 71, 1), (1, 74, 1), (2, 77, 1), (3, 80, 3)], [(0, 76, 1), (1, 74, 1), (2, 71, 1), (3, 68, 2), (5, 71, 1)], [(0, 69, 4), (5, 76, 1)]]
def bar(ci, lv):
    """trilha original: valsa das cartas, em lá menor (celesta, violão e órgão), dois compassos de 3/4"""
    b = np.zeros(nb + 2 * SR); S = BEAT * SR; x = np.arange(nb) / SR; e = np.minimum(1, x / .3) * np.minimum(1, (nb / SR - x) / .3); r, c = CH[ci]
    b[:nb] += (orgao(mf(r - 12), nb) * .016 + sum(orgao(mf(m), nb) for m in c) * .0055) * e
    if not lv: return b
    g = 1.0 if lv == 1 else 1.5
    for k in (0, 3): n = int(BEAT * .8 * SR); t = np.arange(n) / SR; f = mf((r if k == 0 else r - 5) - (0 if r > 41 else 0)); add(b, (np.sin(2 * np.pi * f * t) + .5 * np.sin(4 * np.pi * f * t) + .25 * np.sin(6 * np.pi * f * t)) * np.minimum(1, t / .02) * np.exp(-t * 3.2) * .034 * g, k * S); add(b, tum(58, .10 * g, 7), k * S)
    for k in (1, 2, 4, 5): [add(b, ny(m, .5) * .020 * g, k * S) for m in c]; add(b, sistro(.010 * g), k * S)
    for k, m, d in MEL[ci]: add(b, kalimba(m + 12, 1.3) * .026 * g, k * S)
    return b
def level(t):
    for o, k, d in zip(tl['offs'], tl['keys'], tl['durs']):
        if o <= t < o + d: return 2 if k in ('intro', 'out', 'cta', 'hook') else (0 if t - o > 6 or TLF[0] == 'v' else 1) if k == 'quiz' else 1
    return 2
cache = {}; mus = np.zeros(N + 2 * SR)
for i in range(int(TOT / BAR) + 1):
    key = (i % 8, level(i * BAR + .01))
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
def seta(at, g=.5):
    """flecha: assobio curto e batida seca na madeira"""
    n = int(.4 * SR); t = np.arange(n) / SR; x = rng.randn(n); add(sfx, (lp(x, .35) - lp(x, .12)) * np.sin(np.pi * t / .4) ** 3 * g * .9, (at - .4) * SR); t = np.arange(int(.22 * SR)) / SR; add(sfx, (np.sin(2 * np.pi * np.cumsum(130 + 160 * np.exp(-t * 60)) / SR) * np.exp(-t * 26) + .35 * lp(rng.randn(len(t)), .4) * np.exp(-t * 70)) * g, at * SR)
def pancada(at, g=.7): t = np.arange(int(.4 * SR)) / SR; add(sfx, (np.sin(2 * np.pi * np.cumsum(70 + 90 * np.exp(-t * 40)) / SR) * np.exp(-t * 13) + .3 * lp(rng.randn(len(t)), .25) * np.exp(-t * 40)) * g, at * SR)
WT = lambda key, w, k=0: next(iter([z['t'] for z in json.load(open(f'voz/{key}.json')) if unicodedata.normalize('NFD', z['w'].lower()).encode('ascii', 'ignore').decode().startswith(w)][k:]), 0)
def agua(at, g=.2):
    n = int(.7 * SR); t = np.arange(n) / SR; x = rng.randn(n); add(sfx, (lp(x, .5) - lp(x, .1)) * np.sin(np.pi * np.minimum(1, t / .7)) ** 2 * g, (at - .15) * SR)
    for k in range(5): f0 = 420 + 160 * k; tt = np.arange(int(.09 * SR)) / SR; add(sfx, np.sin(2 * np.pi * np.cumsum(f0 * (1 + 4 * tt)) / SR) * np.exp(-tt * 40) * g * .8, (at + .06 * k) * SR)
def pio(at, f=2600, g=.05, n=3):
    for k in range(n): t = np.arange(int(.11 * SR)) / SR; add(sfx, np.sin(2 * np.pi * np.cumsum(f * (1 + .35 * np.sin(np.pi * t / .11))) / SR) * np.sin(np.pi * t / .11) ** 2 * g, (at + .16 * k) * SR)
def corujao(at, g=.10):
    for k, d in ((0, .28), (.42, .5)): t = np.arange(int(d * SR)) / SR; add(sfx, np.sin(2 * np.pi * 390 * t + 1.2 * np.sin(2 * np.pi * 5 * t)) * np.sin(np.pi * t / d) * g, (at + k) * SR)
def urro(at, g=.35): n = int(1.1 * SR); t = np.arange(n) / SR; x = lp(rng.randn(n), .12) * 1.6 + saw(74, n) * .5; add(sfx, lp(x * (.6 + .4 * np.sign(np.sin(2 * np.pi * 27 * t))), .2) * np.sin(np.pi * t / 1.1) ** 1.3 * g, at * SR)
def fogo(a, b, g=.10):
    n = int((b - a) * SR); t = np.arange(n) / SR; o = lp(rng.randn(n), .06) * .5; k_ = rng.randint(0, n - 900, int((b - a) * 16)); e = np.exp(-np.arange(800) / 90)
    for i in k_: o[i:i + 800] += rng.randn(800) * e * rng.uniform(.3, 1)
    add(sfx, o * g * np.minimum(1, t / .8) * np.clip((b - a - t) / .8, 0, 1), a * SR)
V0 = lambda key, w, k=0: VO[key] + WT(key, w, k)
def maquina(a, b, g=.10):
    """dragão de ferro: batida de trem e chiado de vapor"""
    t = a
    while t < b: add(sfx, tum(64, g * 2.6, 13), t * SR); add(sfx, tum(52, g * 2.0, 13), (t + .16) * SR); n = int(.2 * SR); x = rng.randn(n); add(sfx, (x - lp(x, .3)) * np.exp(-np.arange(n) / SR * 18) * g * .5, (t + .05) * SR); t += .52
def tomba(at, g=.6): pancada(at, g)
def curimbos(at, g=.2, n=2):
    """curimbó: dois tambores de tronco em conversa (sintético, ritmo nosso)"""
    for c in range(n):
        for h, f, v in ((0, 78, 1), (.75, 78, .5), (1.25, 78, .8), (1.75, 78, 1), (.5, 150, .5), (1, 150, .7), (1.5, 150, .5)): add(sfx, atab(f, g * v, 8 if f < 100 else 15), (at + (c * 2 + h) * .5) * SR)
def contas_(at, n=4, g=.10): [add(sfx, kalimba(m, 1.3) * g, (at + .2 * k) * SR) for k, m in enumerate((67, 70, 74, 79)[:n])]
def marteladas(at, n=4, g=.12, gap=.42):
    """martelo no prego: metal seco"""
    for k in range(n): t = np.arange(int(.22 * SR)) / SR; add(sfx, (sum(q * np.sin(2 * np.pi * f * t) for f, q in ((1450, 1), (2310, .6), (3720, .4))) * np.exp(-t * 32) + .8 * lp(rng.randn(len(t)), .5) * np.exp(-t * 90)) * g, (at + gap * k) * SR)
def motor_(a, b, g=.06): n = int((b - a) * SR); t = np.arange(n) / SR; x = lp(saw(46, n) + .6 * saw(69.5, n), .06) * (.7 + .3 * np.sign(np.sin(2 * np.pi * 11 * t))); add(sfx, x * g * np.minimum(1, t / .5) * np.clip((b - a - t) / .5, 0, 1) * 2, a * SR)
def folha(at, g=.12): n = int(.5 * SR); t = np.arange(n) / SR; x = rng.randn(n); add(sfx, (x - lp(x, .45)) * np.sin(np.pi * np.minimum(1, t / .5)) ** 2 * (.5 + .5 * np.abs(np.sin(2 * np.pi * 13 * t))) * g, at * SR)
def risca(at, n=5, g=.05):
    for k in range(n): m = int(.13 * SR); t = np.arange(m) / SR; x = rng.randn(m); add(sfx, (lp(x, .6) - lp(x, .25)) * np.sin(np.pi * t / .13) * g, (at + .19 * k) * SR)
def agogo2(at, g=.10):
    for h, v in ((0, 1), (.15, 0), (.3, 1), (.45, .6), (.6, .6), (.9, 1)): add(sfx, agogo_(v * g, 820 if v > .8 else 1090), (at + h) * SR) if v else None
def reboca(at, n=4, g=.09):
    """mão passando barro na parede"""
    for k in range(n): m = int(.34 * SR); t = np.arange(m) / SR; add(sfx, lp(rng.randn(m), .16) * np.sin(np.pi * t / .34) ** 2 * g * 2.2, (at + .5 * k) * SR)
def passos_c(a, b, g=.10):
    t = a
    while t < b: add(sfx, passo_(g), t * SR); t += .34
def talha(at, n=5, g=.09, gap=.32):
    """faca talhando a madeira: raspada curta e seca"""
    for k in range(n): m = int(.17 * SR); t = np.arange(m) / SR; x = rng.randn(m); add(sfx, (lp(x, .5) - lp(x, .18)) * np.sin(np.pi * np.minimum(1, t / .17)) ** .6 * np.exp(-t * 9) * g * 2, (at + gap * k) * SR); add(sfx, tum(190, g * .5, 40), (at + gap * k + .13) * SR)
def fole_(at, g=.09): [add(sfx, fole(m, .55, g), (at + .02 * k) * SR) for k, m in enumerate((62, 66, 69))]
def moer_(at, n=4, g=.09):
    """pedra moendo pigmento"""
    for k in range(n): m = int(.42 * SR); t = np.arange(m) / SR; x = rng.randn(m); add(sfx, (lp(x, .35) - lp(x, .08)) * np.sin(np.pi * t / .42) ** 1.5 * (.6 + .4 * np.sin(2 * np.pi * 34 * t)) * g * 1.7, (at + .5 * k) * SR)
def pinta_(at, n=5, g=.05): risca(at, n, g)
def sopra_(at, d=1.6, g=.09): n = int(d * SR); t = np.arange(n) / SR; x = rng.randn(n); add(sfx, (lp(x, .28) - lp(x, .06)) * np.sin(np.pi * t / d) ** .7 * (.75 + .25 * np.sin(2 * np.pi * 2.2 * t)) * g * 1.6, at * SR)
def serra_(at, n=4, g=.07):
    for k in range(n): m = int(.30 * SR); t = np.arange(m) / SR; x = rng.randn(m); add(sfx, (lp(x, .45) - lp(x, .15)) * np.sin(np.pi * t / .30) * (.55 + .45 * np.sign(np.sin(2 * np.pi * (62 if k % 2 else 74) * t))) * g * 1.7, (at + .33 * k) * SR)
def broca_(at, n=6, g=.05):
    for k in range(n): m = int(.24 * SR); t = np.arange(m) / SR; f = (230 if k % 2 else 290) * (1 + .3 * np.sin(np.pi * t / .24)); add(sfx, (np.sin(2 * np.pi * np.cumsum(f) / SR) * .4 + (lp(rng.randn(m), .4) - lp(rng.randn(m), .1)) * .7) * np.sin(np.pi * t / .24) * g, (at + .27 * k) * SR)
def moeda_(at, n=3, g=.08): [add(sfx, (np.sin(2 * np.pi * f * np.arange(int(.5 * SR)) / SR) + .5 * np.sin(2 * np.pi * f * 2.41 * np.arange(int(.5 * SR)) / SR)) * np.exp(-np.arange(int(.5 * SR)) / SR * 11) * g, (at + .13 * k) * SR) for k, f in zip(range(n), (2100, 2480, 2230, 2650))]
def cinz(at, n=5, g=.07, gap=.36):
    """martelo no cinzel, cinzel na rocha: tinido curto e farelo de pedra"""
    for k in range(n): t = np.arange(int(.2 * SR)) / SR; add(sfx, (sum(q * np.sin(2 * np.pi * f * t) for f, q in ((2050, 1), (3320, .5), (5100, .25))) * np.exp(-t * 44) + 1.1 * lp(rng.randn(len(t)), .3) * np.exp(-t * 38)) * g, (at + gap * k + .02 * (k % 2)) * SR)
def abelhas_(a, b, g=.03): n = int((b - a) * SR); t = np.arange(n) / SR; x = lp(saw(212, n) + saw(219, n) + .7 * saw(236, n), .15) * (.7 + .3 * np.sin(2 * np.pi * 3.1 * t)); add(sfx, x * g * np.minimum(1, t / .6) * np.clip((b - a - t) / .6, 0, 1), a * SR)
def sis(at, n=4, g=.06): [add(sfx, sistro(g), (at + .3 * k) * SR) for k in range(n)]
def zumb(a, b, g=.03): n = int((b - a) * SR); t = np.arange(n) / SR; x = lp(saw(168 + 0 * t[0], n) + saw(173, n), .2) * (.6 + .4 * np.sin(2 * np.pi * 2.3 * t)); add(sfx, x * g * np.minimum(1, t / .3) * np.clip((b - a - t) / .4, 0, 1), a * SR)
def votos_(at, n=8, g=.05): [add(sfx, (np.sin(2 * np.pi * f * np.arange(int(.3 * SR)) / SR) + .5 * np.sin(2 * np.pi * f * 2.7 * np.arange(int(.3 * SR)) / SR)) * np.exp(-np.arange(int(.3 * SR)) / SR * 16) * g, (at + .11 * k) * SR) for k, f in zip(range(n), (980, 1120, 900, 1260, 1010, 1180, 940, 1070, 1220, 890))]
def murm(a, b, g=.05):
    """burburinho de praça: ruído grave ondulando, sem fala"""
    n = int((b - a) * SR); t = np.arange(n) / SR; x = lp(rng.randn(n), .09) - lp(rng.randn(n), .02); add(sfx, x * (.6 + .4 * np.sin(2 * np.pi * 3.7 * t) * np.sin(2 * np.pi * 1.3 * t)) * g * 2.2 * np.minimum(1, t / .6) * np.clip((b - a - t) / .8, 0, 1), a * SR)
def gota_(at, n=3, g=.09, f=900): [add(sfx, np.sin(2 * np.pi * np.cumsum(f * (1 + .7 * np.arange(int(.12 * SR)) / SR / .12)) / SR) * np.exp(-np.arange(int(.12 * SR)) / SR * 26) * g, (at + .24 * k) * SR) for k in range(n)]
def rio_(a, b, g=.05):
    n = int((b - a) * SR); t = np.arange(n) / SR; x = lp(rng.randn(n), .22) - lp(rng.randn(n), .05); add(sfx, x * (.7 + .3 * np.sin(2 * np.pi * .7 * t) * np.sin(2 * np.pi * 1.9 * t)) * g * 1.6 * np.minimum(1, t / .7) * np.clip((b - a - t) / .8, 0, 1), a * SR)
def mata_(a, b, g=.03):
    """noite na mata: grilos e pios"""
    n = int((b - a) * SR); t = np.arange(n) / SR; add(sfx, np.sin(2 * np.pi * 4300 * t) * (np.sin(2 * np.pi * 17 * t) > .2) * (np.sin(2 * np.pi * 1.1 * t) > -.2) * g * .5 * np.minimum(1, t / .5) * np.clip((b - a - t) / .5, 0, 1), a * SR); pio(a + 1, 2300, g); pio(a + 2.7, 2900, g, 2)
def asas_(at, d=1.2, g=.05, f=62): n = int(d * SR); t = np.arange(n) / SR; x = lp(saw(f, n), .10) + .5 * lp(rng.randn(n), .2); add(sfx, x * (.6 + .4 * np.sin(2 * np.pi * f * .5 * t)) * np.sin(np.pi * t / d) ** .8 * g * 2, at * SR)
def chuva_(a, b, g=.05):
    n = int((b - a) * SR); t = np.arange(n) / SR; x = rng.randn(n); add(sfx, (x - lp(x, .5)) * g * .5 * np.minimum(1, t / .6) * np.clip((b - a - t) / .7, 0, 1), a * SR)
def pagina_(at, g=.12): folha(at, g)
def almas_(a, b, g=.03):
    """vento com vozes ao longe"""
    n = int((b - a) * SR); t = np.arange(n) / SR; x = lp(rng.randn(n), .06); add(sfx, (x * 1.4 + .25 * np.sin(2 * np.pi * 220 * t + 3 * np.sin(2 * np.pi * .7 * t)) * (.5 + .5 * np.sin(2 * np.pi * .31 * t))) * g * 1.6 * np.minimum(1, t / .8) * np.clip((b - a - t) / .8, 0, 1), a * SR)
def luz_(at, n=6, g=.07): [add(sfx, np.sin(2 * np.pi * f * np.arange(int(1.2 * SR)) / SR) * np.exp(-np.arange(int(1.2 * SR)) / SR * 4) * g * .6, (at + .11 * k) * SR) for k, f in zip(range(n), (1047, 1319, 1568, 2093, 2637, 3136))]
def tremor_(a, b, g=.14):
    """ronco grave do chão, com vidros batendo"""
    n = int((b - a) * SR); t = np.arange(n) / SR; x = lp(rng.randn(n), .012) * 3.2 + .5 * np.sin(2 * np.pi * 38 * t) * (.6 + .4 * np.sin(2 * np.pi * 7 * t)); v = (rng.randn(n) - lp(rng.randn(n), .5)) * (np.sin(2 * np.pi * 11 * t) > .86) * .10; add(sfx, (x + v) * g * np.minimum(1, t / .25) * np.clip((b - a - t) / .8, 0, 1), a * SR)
def rac_(at, g=.5): pancada(at, g); n = int(.3 * SR); t = np.arange(n) / SR; add(sfx, rng.randn(n) * np.exp(-t * 26) * g * .3, at * SR)
def cresce_(at, n=8, g=.05): [tone(at + .13 * k, 330 * 1.13 ** (k * (1 + .12 * k)), .13, g, 14) for k in range(n)]
def ping_(at, g=.09): [add(sfx, np.sin(2 * np.pi * f * np.arange(int(.5 * SR)) / SR) * np.exp(-np.arange(int(.5 * SR)) / SR * 9) * g, (at + .09 * k) * SR) for k, f in enumerate((988, 1319))]
def clique_(at, n=1, g=.12, d=.2): [add(sfx, rng.randn(int(.012 * SR)) * np.linspace(1, 0, int(.012 * SR)) * g, (at + d * k) * SR) for k in range(n)]
def curte_(at, n=5, g=.05): [add(sfx, np.sin(2 * np.pi * np.cumsum(700 * (1 + 1.4 * np.arange(int(.09 * SR)) / SR / .09)) / SR) * np.exp(-np.arange(int(.09 * SR)) / SR * 22) * g, (at + .17 * k) * SR) for k in range(n)]
def eco_(at, g=.08): [tone(at + .32 * k, 620, .22, g * .72 ** k, 12) for k in range(7)]
def ratoeira_(at, g=.6): pancada(at, g); tone(at, 2300, .12, .10, 40)
def cavalg_(a, b, g=.10): [add(sfx, _casco(1 - .35 * (k % 3)) * g, (a + .52 * (k // 3) + .14 * (k % 3)) * SR) for k in range(int((b - a) / .52) * 3)]
def _casco(g): t = np.arange(int(.09 * SR)) / SR; return (np.sin(2 * np.pi * 190 * t) + .6 * lp(rng.randn(len(t)), .3)) * np.exp(-t * 55) * g
def espada_(at, g=.10): t = np.arange(int(.8 * SR)) / SR; add(sfx, sum(np.sin(2 * np.pi * f * t) * np.exp(-t * d) for f, d in ((1870, 6), (2930, 8), (4210, 11), (5530, 14))) * g * .5, at * SR); add(sfx, rng.randn(int(.05 * SR)) * np.linspace(1, 0, int(.05 * SR)) * g, at * SR)
def pena_(at, n=6, g=.045): risca(at, n, g)
def lacre_(at, g=.35): pancada(at, g); folha(at + .1, .14)
def queda_(at, d=1.6, g=.07): n = int(d * SR); t = np.arange(n) / SR; add(sfx, np.sin(2 * np.pi * np.cumsum(720 * np.exp(-t / d * 1.3)) / SR) * np.sin(np.pi * np.minimum(1, t / d)) * g, at * SR); sopra_(at, d, .06)
def abre_(at, g=.30): pancada(at, g); sopra_(at + .02, .8, .13)
def choro_(at, g=.05): [add(sfx, (lambda t: np.sin(2 * np.pi * np.cumsum(520 + 160 * np.sin(np.pi * t / .5) + 12 * np.sin(2 * np.pi * 7 * t)) / SR) * np.sin(np.pi * t / .5) ** .7 * g)(np.arange(int(.5 * SR)) / SR), (at + .62 * k) * SR) for k in range(3)]
def lata_(at, g=.10): [tone(at + .16 * k, 1450 - 180 * k, .22, g * .8 ** k, 14) for k in range(3)]
def trama_(at, n=6, g=.07): [(add(sfx, kalimba(m, .9) * g, (at + .14 * k) * SR), clique_(at + .14 * k, 1, .05)) for k, m in enumerate((62, 65, 67, 69, 72, 74, 77)[:n])]
def tecla_(at, n=1, g=.12): [clique_(at + .13 * k, 1, g) for k in range(n)]; tone(at, 1100, .06, .05, 40)
def vidro_(at, g=.10): [tone(at + .035 * k, f, .5, g * .7, 9) for k, f in enumerate((3100, 4200, 2600, 5100, 3700, 4700))]; pancada(at, .4)
def porta_som(at): pancada(at, .45); tone(at + .12, 180, .2, .08, 14)
def areia_(a, b, g=.05): n = int((b - a) * SR); t = np.arange(n) / SR; x = rng.randn(n); add(sfx, (x - lp(x, .6)) * (.5 + .5 * np.sin(2 * np.pi * .7 * t)) * np.minimum(1, t / .3) * np.minimum(1, (t[-1] - t) / .3) * g, a * SR)
def apito_(at, g=.09): [tone(at + .5 * k, f, .42, g, 3) for k, f in enumerate((330, 330))]; [tone(at + .5 * k, f, .42, g * .7, 3) for k, f in enumerate((415, 415))]
def corda_(at, g=.10): clique_(at, 3, g, .14)
def bip_(at, g=.07, n=2): [tone(at + .16 * k, 1240, .09, g, 26) for k in range(n)]
def sirene_(at, d=1.6, g=.06): n = int(d * SR); t = np.arange(n) / SR; f = 700 + 220 * np.sin(2 * np.pi * 1.6 * t); add(sfx, np.sin(2 * np.pi * np.cumsum(f) / SR) * np.minimum(1, t / .05) * np.minimum(1, (d - t) / .25) * g, at * SR)
def boi_(at, g=.10): n = int(.9 * SR); t = np.arange(n) / SR; f = 150 - 30 * t; p = 2 * np.pi * np.cumsum(f) / SR; add(sfx, (np.sin(p) + .5 * np.sin(2 * p) + .3 * np.sin(3 * p)) * np.minimum(1, t / .15) * np.minimum(1, (.9 - t) / .3) * g, at * SR)
def bolha_(a, b, g=.05):
    """líquido borbulhando no tubo"""
    t = a
    while t < b: f = rng.uniform(420, 980); add(sfx, np.sin(2 * np.pi * np.cumsum(f * (1 + .8 * np.arange(int(.09 * SR)) / SR / .09)) / SR) * np.exp(-np.arange(int(.09 * SR)) / SR * 34) * g, t * SR); t += rng.uniform(.10, .32)
def morde_(at, g=.12): n = int(.16 * SR); t = np.arange(n) / SR; x = rng.randn(n); [add(sfx, (lp(x, .5) - lp(x, .12)) * np.exp(-t * 30) * g * 2 * q, (at + d) * SR) for d, q in ((0, 1), (.07, .7), (.13, .4))]
def zap_(at, n=1, g=.05): [tone(at + .22 * k, 190, .14, g, 14, True) for k in range(n)]
def molho_(at, n=5, g=.06):
    """molho de chaves tilintando"""
    for k in range(n): f = rng.choice((2350, 2900, 3480, 4100, 4720)); t = np.arange(int(.32 * SR)) / SR; add(sfx, (np.sin(2 * np.pi * f * t) + .5 * np.sin(2 * np.pi * f * 1.51 * t)) * np.exp(-t * 17) * g, (at + .085 * k + rng.uniform(0, .04)) * SR)
def tranca_(at, g=.45): clique_(at, 1, .14); clique_(at + .16, 1, .10); pancada(at + .3, g); tone(at + .3, 620, .09, .05, 40)
def batida_(at, n=3, g=.5): [pancada(at + .24 * k, g) for k in range(n)]
def pulso_(a, b, g=.07, f=880, p=.95):
    """bipe de monitor cardíaco"""
    t = a
    while t < b: tone(t, f, .09, g, 18); t += p
def lira_(at, ms=(64, 65, 68, 71, 76), g=.10, gap=.11):
    """arpejo de lira antiga"""
    [add(sfx, ny(m, 1.5) * g, (at + gap * k) * SR) for k, m in enumerate(ms)]
def alau_(at, ms=(62, 65, 69, 72), g=.12, gap=.07):
    """acorde dedilhado de alaúde"""
    [add(sfx, ny(m, 1.6) * g, (at + gap * k) * SR) for k, m in enumerate(ms)]
def grilo_(a, b, g=.018, seed=3):
    """grilos na noite: trinados curtos e espaçados"""
    r = np.random.RandomState(seed); t = a
    while t < b: [tone(t + .055 * k, 4300 + 120 * (k % 2), .04, g, 60) for k in range(3)]; t += r.uniform(.7, 1.5)
def corre_(a, b, g=.11, p=.16):
    """passos de corrida em pânico"""
    t = a
    while t < b: add(sfx, passo_(g * (1.2 if int((t - a) / p) % 2 else .9)), t * SR); t += p
def risada_(at, n=5, g=.07, f=300):
    """risada curta de plateia, sintética"""
    [(tone(at + .15 * k, f * (1.12 - .05 * k), .11, g, 16, True), tone(at + .15 * k + .03, f * 1.5 * (1.1 - .05 * k), .10, g * .6, 16, True)) for k in range(n)]
def mugido_(at, g=.13): boi_(at, g)
def latido_(at, n=3, g=.10): [tone(at + .28 * k, 420 - 60 * (k % 2), .12, g, 18, True) for k in range(n)]
def corneta_(at, g=.07): [tone(at + d, f, l, g, 4, True) for d, f, l in ((0, 392, .16), (.18, 392, .16), (.36, 523, .5))]
def chamas_(a, b, g=.07, seed=5):
    """crepitar de vela ou fogueira"""
    r = np.random.RandomState(seed); n = int((b - a) * SR); x = r.randn(n); y = (x - lp(x, .3)) * (r.rand(n) > .996) * 6 + lp(x, .02) * .9; add(sfx, y * np.minimum(1, np.minimum(np.arange(n), n - np.arange(n)) / (.1 * SR)) * g, a * SR)
def zing_(at, g=.09):
    """corda do arco, voo da flecha e pancada curta no alvo"""
    n = int(.22 * SR); t = np.arange(n) / SR; add(sfx, np.sin(2 * np.pi * np.cumsum(240 - 500 * t) / SR) * np.exp(-t * 16) * g * 1.6, at * SR); x = rng.randn(n); add(sfx, (x - lp(x, .5)) * np.sin(np.pi * t / .22) * g * .5, (at + .05) * SR); pancada(at + .26, g * 3.4)
def vira_(at, g=.08):
    """a estação vira: sopro que sobe e sininho"""
    sopra_(at, .7, g); [add(sfx, ny(m, 1.0) * g * .7, (at + .25 + .06 * k) * SR) for k, m in enumerate((72, 76, 79))]
def relo_(a, b, g=.07):
    """tique-taque de relógio"""
    t = a; k = 0
    while t < b: tone(t, 1500 if k % 2 else 1150, .035, g, 70); t += .5; k += 1
def maq_(a, b, g=.05):
    """máquina engasgando: engrenagem, solavanco e vapor"""
    t = a; k = 0
    while t < b: tone(t, 150 if k % 3 else 110, .07, g, 26, True); clique_(t + .05, 1, g); k += 1; t += .17 if k % 7 else .5
    sopra_(b - .3, .7, g)
def paraf_(at, g=.09): [tone(at + .13 * k * (1 - .06 * k), 2300 - 160 * k, .09, g * .8 ** k, 26) for k in range(5)]
def gongo_(at, n=2, g=.16):
    """gongo de ringue: batidas metálicas"""
    for k in range(n): t = np.arange(int(1.3 * SR)) / SR; add(sfx, sum(np.sin(2 * np.pi * f * t) * w for f, w in ((830, 1), (1246, .6), (1990, .35), (2710, .2))) * np.exp(-t * 4.2) * g * .5, (at + .24 * k) * SR)
def soco_(at, g=.5): sopra_(at - .14, .16, .06); pancada(at, g)
def mare(a0, b0, g=.05):
    """ondas do mar: ruído que sobe e desce devagar"""
    n = int((b0 - a0) * SR); t = np.arange(n) / SR; x = rng.randn(n); o = lp(x, .10) * (.35 + .65 * np.sin(np.pi * t / 4.2) ** 2) + .35 * (lp(x, .4) - lp(x, .1)) * np.sin(np.pi * t / 4.2) ** 6; o = o / np.abs(o).max(); add(sfx, o * g * np.minimum(1, t / 1.5) * np.clip((b0 - a0 - t) / 1.5, 0, 1), a0 * SR)
def carimba_(at, g=.5): pancada(at, g); clique_(at + .05, 1, .12); folha(at - .25)
def martel_(at, n=2, g=.55): [(pancada(at + .32 * k, g), clique_(at + .32 * k, 1, .16)) for k in range(n)]
def beat_(a, b, g=.10, bpm=92):
    """batida de rap: bumbo, caixa e chimbal sintéticos"""
    p = 60 / bpm / 2; t = a; k = 0
    while t < b:
        q = min(1, (b - t) / 1.2)
        if k % 8 in (0, 3, 4): n = np.arange(int(.28 * SR)) / SR; add(sfx, np.sin(2 * np.pi * np.cumsum(120 * np.exp(-n * 26) + 46) / SR) * np.exp(-n * 11) * g * 2.2 * q, t * SR)
        if k % 8 in (2, 6): n = np.arange(int(.16 * SR)) / SR; x = rng.randn(len(n)); add(sfx, (x - lp(x, .4)) * np.exp(-n * 26) * g * .9 * q, t * SR)
        n = np.arange(int(.04 * SR)) / SR; x = rng.randn(len(n)); add(sfx, (x - lp(x, .8)) * np.exp(-n * 90) * g * .35 * q, t * SR); t += p; k += 1
def plateia_(a, b, g=.05):
    """vibração da plateia"""
    n = int((b - a) * SR); x = rng.randn(n); t = np.arange(n) / SR; y = lp(x, .16) - lp(x, .04); add(sfx, y / np.abs(y).max() * g * np.minimum(1, t / .3) * np.clip((b - a - t) / .8, 0, 1) * (.8 + .2 * np.sin(2 * np.pi * 5 * t)), a * SR)
def vpag_(at, g=.16):
    """vira uma página grossa de álbum"""
    n = int(.55 * SR); t = np.arange(n) / SR; x = rng.randn(n); add(sfx, (lp(x, .5) - lp(x, .08)) * np.sin(np.pi * t / .55) ** 1.5 * (.6 + .4 * np.sin(2 * np.pi * 17 * t)) * g * 2, at * SR); pancada(at + .5, g * 1.8)
def cola_(at, g=.10): clique_(at, 1, g); pancada(at + .03, g * 2); folha(at - .12)
def flash_(at, g=.09): clique_(at, 2, g, .06); tone(at + .08, 2600, .5, g * .25, 6)
def aves_(a, b, g=.045, seed=4):
    """passarinhos ao amanhecer"""
    r = np.random.RandomState(seed); t0 = a
    while t0 < b:
        f = r.uniform(2300, 3600); [add(sfx, (lambda t: np.sin(2 * np.pi * np.cumsum(f * (1 + .22 * np.sin(np.pi * t / .11))) / SR) * np.sin(np.pi * t / .11) * g)(np.arange(int(.11 * SR)) / SR), (t0 + .15 * k) * SR) for k in range(r.randint(2, 5))]; t0 += r.uniform(.7, 1.5)
def brisa_(a, b, g=.05):
    n = int((b - a) * SR); t = np.arange(n) / SR; x = rng.randn(n); y = lp(x, .1) - lp(x, .02); add(sfx, y / np.abs(y).max() * g * np.minimum(1, t / .8) * np.clip((b - a - t) / .8, 0, 1) * (.7 + .3 * np.sin(2 * np.pi * .4 * t)), a * SR)
def remo_(a, b, g=.06):
    """remos da armada batendo na água, em compasso"""
    t0 = a
    while t0 < b: n = int(.5 * SR); t = np.arange(n) / SR; x = rng.randn(n); add(sfx, (lp(x, .3) - lp(x, .06)) * np.sin(np.pi * t / .5) ** 2 * g * 2, t0 * SR); pancada(t0 - .05 if t0 > .05 else t0, g * 1.6); t0 += 1.05
def bau_(at, g=.05):
    """tampa que range e abre"""
    n = int(.9 * SR); t = np.arange(n) / SR; f = 150 + 90 * t + 14 * np.sin(2 * np.pi * 23 * t); add(sfx, np.sign(np.sin(2 * np.pi * np.cumsum(f) / SR)) * np.sin(np.pi * t / .9) * g * .5, at * SR); pancada(at + .9, g * 6); luz_(at + .9, 5, g)
def fonte_(a, b, g=.05):
    """fonte de água correndo"""
    n = int((b - a) * SR); t = np.arange(n) / SR; x = rng.randn(n); y = lp(x, .55) - lp(x, .2); add(sfx, y / np.abs(y).max() * g * np.minimum(1, t / .5) * np.clip((b - a - t) / .6, 0, 1), a * SR); r = np.random.RandomState(9); [tone(a + q, r.uniform(700, 1500), .06, g * .5, 30) for q in np.arange(.2, b - a - .3, .23)]
def corre2_(at, g=.10): sopra_(at, .9, g); clique_(at + .9, 1, g)
def corrente_(a, b, g=.05):
    """correnteza de rio barrento"""
    n = int((b - a) * SR); t = np.arange(n) / SR; x = rng.randn(n); y = lp(x, .22) - lp(x, .05); add(sfx, y / np.abs(y).max() * g * (.75 + .25 * np.sin(2 * np.pi * .6 * t)) * np.minimum(1, t / .6) * np.clip((b - a - t) / .6, 0, 1), a * SR)
def pene_(at, n=5, g=.06):
    """peneira de garimpo sacudindo"""
    for k in range(n): m = int(.16 * SR); t = np.arange(m) / SR; x = rng.randn(m); add(sfx, (x - lp(x, .5)) * np.sin(np.pi * t / .16) * g, (at + .2 * k) * SR)
def desp_(at, d=1.2, g=.05): n = int(d * SR); t = np.arange(n) / SR; add(sfx, (np.sin(2 * np.pi * 2100 * t) + np.sin(2 * np.pi * 2550 * t)) * (np.sin(2 * np.pi * 19 * t) > 0) * g * np.clip((d - t) / .1, 0, 1), at * SR)
def brilho_(at, n=5, g=.04): luz_(at, n, g)
def conta_(at, n=6, g=.13, gap=.4):
    """contas entrando no fio: madeira e semente"""
    for k in range(n): add(sfx, kalimba((62, 65, 67, 70, 72, 74)[k % 6], 1.1) * g, (at + gap * k) * SR); clique_(at + gap * k, 1, g)
def marac_(at, n=8, g=.11, p=.24): [add(sfx, maraca(g * (1 if k % 4 == 0 else .55)), (at + p * k) * SR) for k in range(n)]
def tearz_(at, n=5, g=.10):
    """tear: a lançadeira corre e o pente bate"""
    for k in range(n): sopra_(at + .62 * k, .3, g * .5); clique_(at + .62 * k + .34, 1, g); pancada(at + .62 * k + .36, g * 2)
def roda_(a, b, g=.5, p=.52):
    """tambor de roda, passo lento"""
    t = a; k = 0
    while t < b: add(sfx, tum(64 if k % 4 == 0 else 78, g * (1 if k % 4 == 0 else .5), 7), t * SR); t += p; k += 1
def ventoz_(a, b, g=.05):
    n = int((b - a) * SR); t = np.arange(n) / SR; x = rng.randn(n); y = lp(x, .12) - lp(x, .03); add(sfx, y / np.abs(y).max() * g * (.55 + .45 * np.sin(2 * np.pi * .35 * t)) * np.minimum(1, t / .7) * np.clip((b - a - t) / .7, 0, 1), a * SR)
def ferro_(at, n=1, g=.09):
    """martelo na bigorna"""
    for k in range(n): t = np.arange(int(.9 * SR)) / SR; add(sfx, sum(np.sin(2 * np.pi * f * t) * w_ for f, w_ in ((1180, 1), (2310, .6), (3420, .4), (4870, .2))) * np.exp(-t * 7) * g, (at + .42 * k) * SR); pancada(at + .42 * k, g * 3)
def atabq_(a, b, g=.22, p=.30):
    """toque simples de atabaque, inventado por nós"""
    t = a; k = 0
    while t < b: x = (1, 0, .5, .7, 0, .8, .5, 0)[k % 8]; add(sfx, atab(88 if k % 8 in (0, 5) else 132, g * x), t * SR) if x else None; t += p; k += 1
def cartas_(at, n=4, gap=.4, g=.13): [(folha(at + gap * k, g), clique_(at + gap * k + .2, 1, g)) for k in range(n)]
def monit_(a, b, g=.035):
    """monitor de hospital"""
    t = a
    while t < b: tone(t, 980, .12, g, 14); t += .95
def rufo_(a, b, g=.10):
    """rufo de caixa que cresce, com prato no fim"""
    t = a
    while t < b: q = (t - a) / (b - a); add(sfx, caixa_(g * (.25 + .75 * q)), t * SR); t += .052
    prato_(b, g)
def prato_(at, g=.10): n = int(1.6 * SR); t = np.arange(n) / SR; x = rng.randn(n); add(sfx, (x - lp(x, .6)) * np.exp(-t * 3.4) * np.minimum(1, t / .003) * g * 1.5, at * SR)
def palmas_(a, b, g=.05):
    """aplauso: muitas palmas curtas"""
    r = np.random.RandomState(8); n = np.arange(int(.03 * SR)) / SR
    for t in r.uniform(a, b, int((b - a) * 42)): q = min(1, (t - a) / .5, (b - t) / .9); x = r.randn(len(n)); add(sfx, (lp(x, .7) - lp(x, .15)) * np.exp(-n * 160) * g * max(0, q) * r.uniform(.4, 1.3), t * SR)
def ohh_(at, g=.06): murm(at, at + 1.6, g)
def cx_(at, n=6, g=.10): [add(sfx, kalimba(m + 12, 1.2) * g, (at + .24 * k) * SR) for k, m in enumerate((69, 72, 76, 81, 80, 76)[:n])]
def rang_(at, g=.05): n = int(.7 * SR); t = np.arange(n) / SR; f = 230 + 60 * np.sin(2 * np.pi * 1.7 * t) + 9 * np.sin(2 * np.pi * 31 * t); add(sfx, np.sign(np.sin(2 * np.pi * np.cumsum(f) / SR)) * np.sin(np.pi * t / .7) * g * .4, at * SR)
Vv = lambda key, *ws: [V0(key, x) for x in ws]
def assombra_(at, d=2.2, g=.035): n = int(d * SR); t = np.arange(n) / SR; f = 560 + 190 * np.sin(np.pi * t / d) + 9 * np.sin(2 * np.pi * 5.5 * t); add(sfx, np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * t / d) ** 1.4 * g, at * SR)
def rangep_(at, d=1.1, g=.05): n = int(d * SR); t = np.arange(n) / SR; x = saw(70 + 60 * t / d * (1 + .1 * np.sin(2 * np.pi * 9 * t)).mean(), n) * (.5 + .5 * np.sign(np.sin(2 * np.pi * (14 + 22 * t / d) * t))); add(sfx, lp(x, .25) * np.sin(np.pi * t / d) * g * 2, at * SR)
baralha = lambda at, n=9, g=.07: [clique_(at + .055 * k, 1, g) for k in range(n)] and folha(at + .5, g)
def coracao_(a, b, g=.5, p=.92):
    """batida do coração"""
    t = a
    while t < b: add(sfx, tum(52, g, 9), t * SR); add(sfx, tum(46, g * .7, 9), (t + .24) * SR); t += p
if TLF[0] == 'v':
    vpag_(V0('curta_0', 'previsao')); luz_(V0('curta_0', 'amor')); coracao_(V0('curta_0', 'medo'), V0('curta_0', 'medo') + 1.6, .35); vpag_(VO['curta_1'] + .2); luz_(V0('curta_1', 'machado')); assombra_(V0('curta_2', 'futuro')); baralha(V0('curta_2', 'cinco'), 14)
    [clique_(t_, 1, .12) for t_ in Vv('curta_3', 'vilela', 'rita', 'camilo')]; coracao_(V0('curta_4', 'apaixonam'), V0('curta_4', 'apaixonam') + 2.4, .4); folha(VO['curta_5'] + .2); tone(V0('curta_5', 'sabe'), 196, .8, .09, 4); assombra_(V0('curta_5', 'nunca')); passos_c(VO['curta_6'] + .2, VO['curta_6'] + 2, .08); vpag_(V0('curta_6', 'cartomante')); risada_(V0('curta_6', 'conta') + .6, 6, .06)
    folha(V0('curta_7', 'bilhete')); coracao_(V0('curta_7', 'pensa'), V0('curta_7', 'pensa') + 3, .45); pancada(V0('curta_8', 'carroca') + .3, .8); madeira_ = [pancada(V0('curta_8', 'carroca') + .5 + .16 * k, .3) for k in range(3)]; sino(V0('curta_8', 'cartomante'), 330, .08); passos_c(VO['curta_9'] + .3, V0('curta_9', 'mulher') - .3, .09); luz_(V0('curta_9', 'nada')); moeda_(V0('curta_10', 'paga'), 9, .07); aves_(V0('curta_10', 'feliz') - .5, V0('curta_10', 'feliz') + 1.2, .04)
    rangep_(VO['curta_11'] + .7, 1.2, .06); tone(V0('curta_11', 'rita'), 131, 1.6, .13, 2); tone(V0('curta_11', 'seguida'), 110, 1.6, .13, 2); tone(V0('curta_11', 'errada'), 165, .8, .10, 4); vira_(V0('curta_12', 'ironia')); coracao_(V0('curta_12', 'medo'), V0('curta_12', 'medo') + 1.6, .4); tone(V0('curta_13', 'crime'), 220, .4, .09, 7); sino(V0('curta_13', 'feminicidio'), 294, .10); luz_(V0('curta_14', 'olho')); [clique_(t_, 1, .1) for t_ in Vv('curta_14', 'conto', 'realismo', 'terceira')]
else:
    baralha(.6, 16); sino(1.4, 330, .10); vpag_(V0('intro', 'vire')); assombra_(V0('intro', 'previsao'))
    folha(V0('par_0', 'bilhete')); coracao_(V0('par_0', 'medo'), V0('par_0', 'medo') + 2, .4); rangep_(V0('par_0', 'porta'), 1.1, .06); passos_c(V0('par_1', 'sobe') - 1, V0('par_1', 'sobe') + 1.6, .08); vpag_(V0('par_2', 'cartomante')); luz_(V0('par_3', 'certo')); tone(V0('par_3', 'errado'), 165, .9, .11, 3); clique_(V0('par_4', 'mentiu')); assombra_(V0('par_4', 'acredita'))
    pena_(VO['aut_0'] + .3, 8); aves_(VO['aut_1'], VO['aut_1'] + 5, .03); [clique_(t_, 1, .1) for t_ in Vv('aut_2', 'tipografo', 'revisor', 'redator', 'funcionario')]; pagina_(V0('aut_3', 'memorias')); palmas_(V0('aut_3', 'primeiro'), V0('aut_3', 'primeiro') + 2.6, .035); tone(V0('aut_4', 'nao'), 196, .5, .09, 5); assombra_(V0('aut_4', 'sabe'))
    pagina_(VO['ctx_0'] + .4); [clique_(t_, 1, .1) for t_ in Vv('ctx_0', 'conto', 'gazeta', 'livro')]; [clique_(V0('ctx_1', 'ruas') - .4 + d_, 1, .13) for d_ in (0, 1.1, 2.3, 3.5)]; vidro_(V0('ctx_2', 'adulterio'), .05); moeda_(V0('ctx_2', 'interesse'), 3, .06); risada_(V0('ctx_3', 'rir'), 5, .06); [clique_(t_, 1, .1) for t_ in Vv('ctx_4', 'rita', 'vilela', 'camilo', 'cartomante')]; baralha(V0('ctx_5', 'seis') - .4, 12)
    [(vpag_(D[f'f{k}'][0] + .7), sino(D[f'f{k}'][0] + 1.2, 330, .09)) for k in range(1, 7)]
    risada_(V0('f1_1', 'ri', 1), 6, .07); baralha(V0('f1_2', 'leu'), 8); luz_(V0('f1_2', 'nao')); sino(V0('f1_3', 'hamlet'), 262, .08); luz_(V0('f1_4', 'intertextualidade')); tone(V0('f1_5', 'argumento'), 220, .4, .08, 7); assombra_(V0('f1_5', 'crendices')); passos_c(VO['f1_6'] + .5, VO['f1_6'] + 3, .06); tone(V0('f1_6', 'marido'), 165, .9, .10, 3)
    relo_(VO['f2_1'] + .2, VO['f2_1'] + 3, .05); vira_(V0('f2_1', 'volta')); martel_(V0('f2_2', 'magistrado') - .1, 2, .4); clique_(V0('f2_2', 'emprego')); [clique_(t_, 1, .1) for t_ in Vv('f2_3', 'trinta', 'vinte', 'camilo')]; sino(VO['f2_4'] + .4, 196, .09); luz_(V0('f2_4', 'coracao')); clique_(V0('f2_5', 'bengala')); folha(V0('f2_5', 'cartao')); coracao_(V0('f2_5', 'tira'), V0('f2_5', 'tira') + 2, .4); sis(V0('f2_6', 'serpente') - .3, 5, .05); tone(V0('f2_6', 'culpa'), 175, .8, .09, 4); vira_(V0('f2_6', 'adeus'))
    folha(VO['f3_1'] + .2); [tone(t_, f_, .6, .09, 5) for t_, f_ in zip(Vv('f3_1', 'imoral', 'perfido', 'todos'), (220, 196, 165))]; passos_c(V0('f3_2', 'sumindo'), V0('f3_2', 'sumindo') + 1.6, .06); [clique_(t_, 1, .1) for t_ in Vv('f3_3', 'afastou', 'cartomante', 'comeco') if t_ > VO['f3_3']]; [folha(VO['f3_4'] + .2 + .2 * k, .07) for k in range(7)]; assombra_(V0('f3_4', 'nunca')); [tone(t_, 147, .8, .09, 4) for t_ in Vv('f3_5', 'sombrio', 'pouco', 'desconfiado')]; coracao_(V0('f3_5', 'cerco'), V0('f3_5', 'cerco') + 1.6, .4); [clique_(V0('f3_6', 'sinais') - .5 + .25 * k, 1, .12) for k in range(4)]; luz_(V0('f3_6', 'junta'))
    folha(V0('f4_1', 'bilhete')); tone(V0('f4_1', 'vem'), 165, .9, .10, 3); assombra_(V0('f4_2', 'tremula')); coracao_(V0('f4_2', 'medo') - .4, V0('f4_2', 'medo') + 1.6, .45); tone(V0('f4_3', 'furioso'), 131, 1, .11, 3); cavalg_(V0('f4_4', 'tilburi'), V0('f4_4', 'para') - .5, .10); pancada(V0('f4_4', 'para'), .5); pancada(V0('f4_5', 'tombou') - .15, .9); [pancada(V0('f4_5', 'tombou') + .1 + .17 * k, .3) for k in range(3)]; sino(V0('f4_5', 'cartomante'), 330, .08); assombra_(V0('f4_6', 'sente')); rangep_(V0('f4_6', 'perdia'), 1.1, .06)
    passos_c(VO['f5_1'] + .2, V0('f5_1', 'cartomante') - .6, .09); assombra_(V0('f5_1', 'olhos')); coracao_(VO['f5_2'] + .3, VO['f5_2'] + 3.2, .4); baralha(VO['f5_3'] + .2, 9); luz_(V0('f5_3', 'mim')); [vpag_(t_) for t_ in Vv('f5_4', 'nada', 'terceiro', 'tudo')]; moeda_(V0('f5_5', 'dois'), 2, .07); moeda_(V0('f5_5', 'dez'), 9, .07); luz_(V0('f5_5', 'ragazzo')); vira_(V0('f5_6', 'agora')); moeda_(V0('f5_6', 'comprou'), 4, .07)
    cavalg_(VO['f6_1'], VO['f6_1'] + 7, .08); mare(VO['f6_1'], VO['f6_1'] + 9, .05); cresce_(V0('f6_2', 'quanto')); vento(VO['f6_3'], VO['f6_3'] + 8, .04); rangep_(V0('f6_3', 'abre') - .3, 1.2, .07); coracao_(V0('f6_3', 'rosto'), V0('f6_3', 'sinal') + 1, .4); tone(V0('f6_4', 'rita'), 131, 1.8, .13, 2); tone(V0('f6_4', 'seguida'), 110, 1.8, .13, 2); sino(V0('f6_4', 'acaba'), 220, .10); sino(V0('f6_5', 'feminicidio'), 294, .10); [tone(t_, 220, .4, .09, 7) for t_ in Vv('f6_5', 'crime', 'defesa')]; martel_(V0('f6_5', 'stf'), 2, .4); [tone(V0('f6_6', 'errou') + .3 * k, 196, .4, .09, 6) for k in (0, 1)]; coracao_(V0('f6_6', 'vontade'), V0('f6_6', 'vontade') + 1.6, .4)
    [vpag_(VO['conc_0'] + .5 + .12 * k, .07) for k in range(6)]; lata_(V0('conc_1', 'medo') + .5, .06); coracao_(V0('conc_1', 'medo'), V0('conc_1', 'medo') + 1.4, .4); tone(V0('conc_2', 'mentira'), 147, 1, .10, 3); luz_(V0('conc_3', 'escuta'))
    luz_(V0('gen_0', 'olho')); [clique_(t_, 1, .1) for t_ in Vv('gen_1', 'curta', 'poucos', 'impacto')]; assombra_(V0('gen_2', 'cabeca')); vira_(V0('gen_3', 'volta')); clique_(V0('gen_3', 'corre')); [tone(t_, 220, .35, .09, 7) for t_ in Vv('gen_4', 'acerta', 'autor', 'defende')]; [clique_(t_, 1, .1) for t_ in Vv('gen_5', 'historia', 'sociologia', 'filosofia')]; [clique_(t_, 1, .1) for t_ in Vv('gen_6', 'memorias', 'caso')]
    folha(VO['ofi_0'] + .2); pagina_(VO['ofi_1'] + .2); [tone(V0(f'ofi_{k}', 'errado'), 220, .35, .09, 7) for k in (2, 3, 4)]; carimba_(V0('ofi_5', 'gabarito'), .3); luz_(V0('ofi_6', 'razao'))
    [clique_(V0('out', x), 1, .08) for x in ('obra', 'cena', 'triangulo', 'comeco', 'virada', 'final', 'chave', 'lembre')]; palmas_(V0('out', 'bons'), V0('out', 'bons') + 3, .03)
if TLF[0] != 'v':
    for k in range(3): add(sfx, tum(52, .55, 4), (.5 + .45 * k) * SR)
    for k, o in zip(tl['keys'], tl['offs']):
        if k[0] == 'f' and k[1:].isdigit(): n_ = (0, 3, 5, 7, 10, 12)[int(k[1:]) - 1]; add(sfx, tum(50, .75, 3.6), (o + 1.35) * SR); add(sfx, tum(50, .4, 5), (o + 1.75) * SR); add(sfx, kalimba(70 + n_, 1.6) * .16, (o + 1.4) * SR)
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
    add(dm, toca(n_), a * SR); act[int(a * SR):int((a + ddur(n_) + .3) * SR)] = 1.35
k = int(.35 * SR); duck = np.clip(np.maximum(uniform_filter1d(act, k), uniform_filter1d(np.roll(act, -k // 2), k)), 0, 1.35)
m = mus * 1.7 * (1 - .74 * np.minimum(duck, 1.35)) + sfx * (1 - .5 * duck) + vo + dm; t = np.arange(N) / SR; m *= np.minimum(1, t) * np.clip((TOT - t) / 2, 0, 1); m = np.tanh(m * 1.05); m = m / np.abs(m).max() * .92
pcm = (np.stack([m, np.roll(m, 90) * .3 + m * .7], 1)[:int(TOT * SR)] * 32767).astype(np.int16)
with wave.open(OUTF, 'wb') as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.tobytes())
print('ok', TOT)
