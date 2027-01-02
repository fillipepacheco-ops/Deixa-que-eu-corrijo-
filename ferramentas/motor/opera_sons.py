# Sons de "La Traviata – Brindisi" (PAS 2): copiar para o audio.py da obra. ev/em (efeito na palavra falada), tim (taças que se tocam), enche (taça enchendo), triste_ (arpejo menor), grito_.
# Trilha: valsa de salão em si bemol maior: trocar CH e MEL do audio.py por estes e usar BEAT = 60 / 132.
CH = [(46, [58, 62, 65]), (41, [57, 60, 63]), (46, [58, 62, 65]), (43, [58, 62, 67]), (39, [58, 63, 67]), (46, [58, 62, 65]), (48, [57, 63, 67]), (41, [57, 60, 63])]
MEL = [[(0, 70, 2), (2, 74, 1), (3, 77, 2), (5, 74, 1)], [(0, 75, 2), (2, 72, 1), (3, 69, 3)], [(0, 70, 1), (1, 72, 1), (2, 74, 1), (3, 82, 2), (5, 77, 1)], [(0, 79, 2), (2, 77, 1), (3, 74, 3)], [(0, 75, 2), (2, 79, 1), (3, 82, 2), (5, 79, 1)], [(0, 77, 2), (2, 74, 1), (3, 70, 3)], [(0, 72, 2), (2, 75, 1), (3, 79, 2), (5, 75, 1)], [(0, 74, 1), (1, 72, 1), (2, 69, 1), (3, 70, 3)]]
def ev(fn, key, wd=None, d=0.0, k=0, **kw): fn(VO[key] + (WT(key, wd, k) if wd else 0) + d, **kw) if key in VO else None
def em(fn, key, wd=None, d=0.0, dur=3.0, k=0, **kw): (lambda a: fn(a, a + dur, **kw))(VO[key] + (WT(key, wd, k) if wd else 0) + d) if key in VO else None
def tim(at, n=1, g=.07):
    """taças que se tocam"""
    for j in range(n): t = np.arange(int(1.1 * SR)) / SR; f = (2093, 2349, 2637)[j % 3]; add(sfx, sum(np.sin(2 * np.pi * f * r * t) * q * np.exp(-t * e) for r, q, e in ((1, 1, 4.5), (2.32, .5, 7), (4.25, .25, 11))) * np.minimum(1, t / .002) * g, (at + .16 * j) * SR)
def enche(at, du=1.1, g=.05):
    d = du
    """líquido enchendo a taça: o som sobe"""
    n = int(d * SR); t = np.arange(n) / SR; x = rng.randn(n); add(sfx, (np.sin(2 * np.pi * np.cumsum(380 + 620 * (t / d) ** 2 + 40 * np.sin(2 * np.pi * 21 * t)) / SR) * .7 + (lp(x, .4) - lp(x, .15))) * np.sin(np.pi * np.minimum(1, t / d)) ** .6 * g, at * SR)
def triste_(at, g=.05): [add(sfx, ny(m, 2.2) * g * 1.6, (at + .22 * k) * SR) for k, m in enumerate((70, 66, 63, 58))]
def grito_(at, g=.09): tone(at, 233, .5, g, 6)
