# Sons e trilha de coco com eletrônica (Jack Soul Brasileiro): colar no audio.py da obra. bar() e level() são a trilha; o resto são efeitos.
def bar(ci, lv):
    """trilha original: coco com batida eletrônica (violão percussivo, zabumba, pandeiro, baixo), em lá"""
    b = np.zeros(nb + 2 * SR); S = BEAT * SR; x = np.arange(nb) / SR; e = np.minimum(1, x / .2) * np.minimum(1, (nb / SR - x) / .2); r, c = CH[ci]; b[:nb] += sum(orgao(mf(m), nb) for m in c[:3]) * .0045 * e
    if not lv: return b
    g = 1.0 if lv == 1 else 1.5
    for h in (0, 2):
        for k, v in ((0, 1), (.75, .7), (1.5, .9)): add(b, tum(56, .15 * v * g, 8), (h + k) * S)
        for k in range(8): add(b, pand_(.026 * g * (1 if k % 4 == 3 else .5 if k % 2 else .7)), (h + k * .25) * S)
        add(b, (hat() * .02 * g), (h + .5) * S); add(b, caixa_(.035 * g), (h + 1) * S)
        for k, m in ((0, r), (.75, r), (1.5, r + 7)): n = int(.42 * SR); t = np.arange(n) / SR; add(b, (np.sin(2 * np.pi * mf(m) * t) + .4 * np.sin(4 * np.pi * mf(m) * t)) * np.exp(-t * 6) * np.minimum(1, t / .01) * .045 * g, (h + k) * S)
    for k in RIF: [add(b, ny(m, .32) * .019 * g, k * .25 * S) for m in c[1:]]
    for k, m in MEL[ci]: add(b, kalimba(m, .8) * .022 * g, k * S)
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
def pdr(at, g=.16): [add(sfx, pand_(g * v), (at + .13 * k) * SR) for k, v in enumerate((1, .4, .5, .9, .4, 1))]
def arranha(at, g=.07):
    """scratch de vinil"""
    for k, (d, s_) in enumerate(((.14, 1), (.12, -1), (.2, 1))): n = int(d * SR); t = np.arange(n) / SR; f = 500 + s_ * 2600 * t / d * (1 if s_ > 0 else .35) + (0 if s_ > 0 else 1200); add(sfx, (lp(rng.randn(n), .5) * .6 + np.sign(np.sin(2 * np.pi * np.cumsum(np.maximum(f, 120)) / SR)) * .3) * np.sin(np.pi * t / d) * g, (at + .15 * k) * SR)
def coax(at, n=2, g=.10):
    for k in range(n): m = int(.26 * SR); t = np.arange(m) / SR; add(sfx, lp(saw(118, m) * (.5 + .5 * np.sign(np.sin(2 * np.pi * 36 * t))), .22) * np.sin(np.pi * t / .26) * g * 2, (at + .34 * k) * SR)
def blip(at, g=.06): [tone(at + .07 * k, f, .07, g, 26) for k, f in enumerate((880, 1320, 1760, 1175))]
