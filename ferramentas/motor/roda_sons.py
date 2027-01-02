# Trilha em ré menor 6/8 (violão, kalimba, tambor) e ajudantes de efeito de "Povoada". Colar no audio.py no lugar de MEL/CH/bar (pôr BEAT = 60 / 152) e antes do bloco de efeitos.
# DEMO de canto: voz só e coro + tambores com a MESMA frase; instrumento de percussão com cor None não aparece no rolo().
MEL = [[(0, 69, 1.5), (1.5, 72, 1.5), (3, 74, 3)], [(0, 72, 1.5), (1.5, 69, 1.5), (3, 67, 3)], [(0, 65, 1.5), (1.5, 67, 1.5), (3, 69, 3)], [(0, 67, 1.5), (1.5, 65, 1.5), (3, 62, 3)], [(0, 69, 1), (1, 72, 1), (2, 74, 1), (3, 77, 3)], [(0, 74, 1.5), (1.5, 72, 1.5), (3, 69, 3)], [(0, 67, 1.5), (1.5, 69, 1.5), (3, 65, 3)], [(0, 64, 3), (3, 62, 3)]]
CH = [(38, [62, 65, 69]), (38, [62, 65, 69]), (41, [60, 65, 69]), (43, [62, 67, 70]), (38, [62, 65, 69]), (34, [62, 65, 70]), (36, [60, 64, 67]), (38, [62, 65, 69])]
def bar(ci, lv):
    """trilha original em ré menor, 6/8: violão, kalimba e tambor leve"""
    b = np.zeros(nb + 2 * SR); S = BEAT * SR; x = np.arange(nb) / SR; e = np.minimum(1, x / .3) * np.minimum(1, (nb / SR - x) / .3); r, c = CH[ci]
    b[:nb] += sum(orgao(mf(m), nb) for m in c) * .0045 * e
    if not lv: return b
    g = 1.0 if lv == 1 else 1.5
    for k, m in zip(range(6), (r + 12, c[0], c[1], r + 19 if r < 40 else r + 12, c[2], c[1])): add(b, ny(m, .8) * .030 * g, k * S)
    for k, f, v in ((0, 84, 1), (1, 140, .4), (2, 140, .6), (3, 84, .7), (4, 140, .45), (5, 140, .7)): add(b, atab(f, v * .045 * g, 9), k * S)
    for k in (2, 5): add(b, maraca(.014 * g), k * S)
    for k, m, d in MEL[ci]: add(b, kalimba(m + 12, 1.4) * .024 * g, k * S)
    return b
def ev(fn, key, wd=None, d=0.0, k=0, **kw): fn(VO[key] + (WT(key, wd, k) if wd else 0) + d, **kw) if key in VO else None
def em(fn, key, wd=None, L=3.0, d=0.0, **kw): (lambda t: fn(t, t + L, **kw))(VO[key] + (WT(key, wd) if wd else 0) + d) if key in VO else None
def toque(at, n=6, g=.16):
    """toque curto de tambor e palma, ritmo nosso"""
    for k in range(n): add(sfx, atab(92 if k % 3 == 0 else 146, g * (1 if k % 3 == 0 else .55), 9), (at + .2 * k) * SR)
L_ = lambda *z: [ev(luz_, *x) for x in z]
C_ = lambda key, *ws: [ev(clique_, key, x, g=.1) for x in ws]
