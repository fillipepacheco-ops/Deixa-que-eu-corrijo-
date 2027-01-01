# Sons de "Farinha" (Djavan, PAS 2): xote sintético. Copiar para o audio.py da obra, depois das percussões.
# sanf (sanfona), trg (triângulo), zab_ (zabumba), trilha bar() de xote em sol, e efeitos: ev/em (efeito na palavra falada, ignora a fala que não existe), penei_, graos_, plim, papel_, tri3, zab3, sanf3, guit_.
# No DEMO: instrumentos 'zab', 'triangulo' (nota = intensidade) e 'fole' (nota midi; acrescentar o ramo 'fole' no toca()). BEAT = .68; BAR = 4 * BEAT.

CH = [(43, [59, 62, 67]), (43, [59, 62, 65]), (48, [60, 64, 67]), (43, [59, 62, 67]), (45, [60, 64, 69]), (50, [60, 62, 66]), (43, [59, 62, 67]), (41, [57, 60, 65])]
MEL = [[(0, 67, .5), (.75, 67, .25), (1, 69, .5), (1.5, 71, .5), (2, 74, 1)], [(0, 74, .5), (.75, 71, .25), (1, 69, .5), (1.5, 65, .5), (2, 67, 1)], [(0, 72, .5), (.75, 72, .25), (1, 71, .5), (1.5, 69, .5), (2, 67, 1)], [(0, 71, .5), (.5, 69, .5), (1, 67, 2)],
       [(0, 69, .5), (.75, 72, .25), (1, 76, .5), (1.5, 74, .5), (2, 72, 1)], [(0, 74, .5), (.75, 72, .25), (1, 69, .5), (1.5, 66, .5), (2, 69, 1)], [(0, 71, .5), (.75, 74, .25), (1, 71, .5), (1.5, 69, .5), (2, 67, 1)], [(0, 65, .5), (.5, 69, .5), (1, 72, 1), (2.5, 71, .5), (3, 69, .5)]]
def sanf(m, d, g=1.0):
    """sanfona sintética: duas palhetas quase afinadas"""
    n = int((d + .06) * SR); t = np.arange(n) / SR; f = mf(m); x = sum(sum(np.sin(2 * np.pi * f * k * h * t + h) / h ** 1.15 for h in (1, 2, 3, 4, 5, 7)) for k in (.997, 1.004)); return x * .3 * np.minimum(1, t / .03) * np.clip((d + .05 - t) / .06, 0, 1) * (1 + .06 * np.sin(2 * np.pi * 5.5 * t)) * g
def trg(g=1.0, ab=True): t = np.arange(int((.34 if ab else .07) * SR)) / SR; return sum(q * np.sin(2 * np.pi * f * t) for f, q in ((3300, .8), (5230, .6), (7480, .4), (9100, .2))) * np.exp(-t * (11 if ab else 55)) * g * .5
def zab_(g=1.0): return (tum(54, 1, 7) + (pand_(.25)[:int(.05 * SR)].sum() * 0)) * g if g > .55 else tamb_(g * .5)
PERC.update({'zab': zab_, 'triangulo': lambda g: trg(g, g > .7)})
def bar(ci, lv):
    """trilha original: xote de cozinha (sanfona, violão, zabumba e triângulo), em sol"""
    b = np.zeros(nb + 2 * SR); S = BEAT * SR; x = np.arange(nb) / SR; e = np.minimum(1, x / .2) * np.minimum(1, (nb / SR - x) / .2); r, c = CH[ci]; b[:nb] += sum(orgao(mf(m), nb) for m in c) * .006 * e
    if not lv: return b
    g = 1.0 if lv == 1 else 1.5
    for h in (0, 2):
        add(b, tum(54, .17 * g, 7), h * S); add(b, tum(54, .10 * g, 9), (h + 1.5) * S); add(b, tamb_(.018 * g), (h + 1) * S)
        for k, v in ((0, .5), (.5, .3), (.75, .9), (1, .5), (1.5, .3), (1.75, .9)): add(b, trg(.020 * v * g, v > .7), (h + k) * S)
        add(b, ny(r, .8) * .05 * g, h * S); add(b, ny(r + 7, .6) * .04 * g, (h + 1.5) * S); [add(b, ny(m, .4) * .020 * g, (h + k) * S) for k in (.75, 1.25) for m in c]
    for k, m, d in MEL[ci]: add(b, sanf(m, d * BEAT, .026 * g), k * S)
    return b
# ramo do toca():
#         elif inst == 'fole':
#             for m, d in notas:
#                 if m: add(o, sanf(m, d * q * .95, .5) * g, p * SR)
#                 p += d * q
def ev(fn, key, wd=None, d=0.0, k=0, **kw):
    if key in VO: fn(VO[key] + (WT(key, wd, k) if wd else 0) + d, **kw)
def em(fn, key, wd=None, d=0.0, dur=2.0, k=0, **kw):
    if key in VO: a = VO[key] + (WT(key, wd, k) if wd else 0) + d; fn(a, a + dur, **kw)
def penei_(at, n=5, g=.07): [add(sfx, maraca(g * (1 if k % 2 else .7)), (at + .21 * k) * SR) for k in range(n)]
def graos_(at, dd=1.3, g=.05): d = dd; n = int(d * SR); t = np.arange(n) / SR; x = rng.randn(n); add(sfx, (x - lp(x, .5)) * np.sin(np.pi * t / d) ** .8 * g * (.7 + .3 * np.sin(2 * np.pi * 6 * t)), at * SR)
def plim(at, m=79, g=.11): add(sfx, kalimba(m, 1.3) * g, at * SR)
def papel_(at): folha(at, .13); folha(at + .3, .10)
def ralar_(at, n=5, g=.05): serra_(at, n, g)
def tri3(at, g=.06): [add(sfx, trg(g * v, v > .7), (at + k) * SR) for k, v in ((0, .5), (.17, .9), (.4, .5), (.57, .9))]
def zab3(at, g=.5): [add(sfx, tum(54, g * v, 7), (at + k) * SR) for k, v in ((0, 1), (.5, .6))]
def sanf3(at, g=.06): [add(sfx, sanf(m, .9, g), (at + .02 * k) * SR) for k, m in enumerate((62, 67, 71))]
def guit_(at, g=.10):
    for k, m in enumerate((67, 70, 72, 74)): x = np.tanh(nylon(mf(m), .8) * 5) * np.exp(-np.arange(int(.8 * SR)) / SR * 3); add(sfx, lp(x, .4) * g, (at + .13 * k) * SR)
