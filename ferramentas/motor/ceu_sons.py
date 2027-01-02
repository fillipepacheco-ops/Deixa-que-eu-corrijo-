# Trilha "céu de madeira" (ré maior: harpa, órgão suave, celesta) e efeitos do teto de Ataíde (PAS 2). Colar no audio.py no lugar de CH, MEL e bar (BEAT = 60 / 104). harpa_ = arpejo de harpa; degrau_ = passos no andaime.
CH = [(38, [62, 66, 69]), (45, [61, 64, 69]), (47, [62, 66, 71]), (42, [61, 66, 69]), (43, [62, 67, 71]), (38, [62, 66, 69]), (43, [62, 67, 71]), (45, [61, 64, 69])]
MEL = [[(0, 78, 2), (2, 76, 1), (3, 74, 3)], [(0, 73, 1), (1, 74, 1), (2, 76, 1), (3, 69, 3)], [(0, 74, 2), (2, 73, 1), (3, 71, 3)], [(0, 69, 1), (1, 73, 1), (2, 78, 1), (3, 76, 3)], [(0, 79, 2), (2, 78, 1), (3, 76, 1), (4, 74, 2)], [(0, 78, 3), (3, 81, 3)], [(0, 79, 1), (1, 78, 1), (2, 76, 1), (3, 74, 1), (4, 71, 2)], [(0, 73, 2), (2, 76, 1), (3, 69, 3)]]
def bar(ci, lv):
    """trilha original "céu de madeira", em ré maior, compasso de três: harpa, órgão suave, celesta"""
    b = np.zeros(nb + 2 * SR); S = BEAT * SR; x = np.arange(nb) / SR; e = np.minimum(1, x / .4) * np.minimum(1, (nb / SR - x) / .4); r, c = CH[ci]
    b[:nb] += (orgao(mf(r), nb) * .010 + sum(orgao(mf(m), nb) for m in c) * .0060) * e
    if not lv: return b
    g = 1.0 if lv == 1 else 1.5
    for k, m in enumerate((r, c[0] - 12, c[1] - 12, c[2] - 12, c[0], c[1], c[2], c[1], c[0], c[2] - 12, c[1] - 12, c[0] - 12)): add(b, ny(m + (0 if k else 0), 1.3) * .026 * g * (1.2 if k in (0, 6) else .8), k * .5 * S)
    for k, m, d in MEL[ci]: add(b, kalimba(m + 12, 1.5) * .020 * g, k * S)
    if lv == 2: [add(b, orgao(mf(m), int(d * S)) * .006 * np.minimum(1, np.arange(int(d * S)) / 2000), k * S) for k, m, d in MEL[ci]]
    return b
def harpa_(at, ms=(62, 66, 69, 74, 78, 81), g=.09): [add(sfx, ny(m, 1.8) * g, (at + .07 * k) * SR) for k, m in enumerate(ms)]
def degrau_(at, n=4): [add(sfx, passo_(.10) + 0, (at + .22 * k) * SR) for k in range(n)]
