# Desenhos de "Eu só peço a Deus" (PAS 2): gente de 1850 de corpo inteiro (fg), cavaleiro a galope (cavg), fazenda com casa-grande e senzala (fazenda), corrente que se quebra (chainz), placa de rodovia, fita, estátua.
# Regra: pessoas escravizadas com dignidade, sem tortura e sem caricatura.
from engine import *
from engine import _morro
TERRA_, CREME_, CAL_, TELHA_ = (150, 84, 52), (238, 226, 198), (244, 236, 220), (168, 74, 48)
FG = {'pai': (SKINS[0], (232, 220, 190), (150, 122, 88), None), 'filho': (SKINS[0], (222, 196, 140), (128, 104, 78), None), 'tia': (SKINS[2], (214, 120, 80), (190, 170, 140), None), 'muc': (SKINS[0], (240, 234, 220), (150, 170, 190), None), 'avo': (SKINS[2], (206, 190, 150), (120, 100, 80), None),
      'cap': (SKINS[4], (96, 70, 52), (66, 54, 50), (52, 38, 32)), 'cap2': (SKINS[3], (92, 84, 64), (60, 56, 60), (60, 44, 34)), 'cap3': (SKINS[2], (84, 66, 60), (56, 50, 52), (48, 36, 32)), 'capz': (SKINS[1], (120, 104, 74), (78, 66, 56), (196, 160, 96)),
      'cor': (SKINS[3], (60, 52, 66), (74, 64, 70), (232, 226, 214)), 'esp': (SKINS[3], (150, 60, 90), (128, 48, 78), None), 'band': (SKINS[3], (128, 88, 52), (90, 66, 48), (92, 62, 40)), 'jov': (SKINS[0], (249, 210, 60), (54, 74, 120), None), 'jov2': (SKINS[2], (84, 160, 200), (50, 54, 74), None), 'rap': (SKINS[1], (40, 44, 60), (60, 74, 110), (249, 210, 60)), 'ind': (SKINS[1], SKINS[1], (170, 60, 50), None), 'prof': (SKINS[4], (84, 150, 120), (60, 64, 84), None)}
FG.update(filz=(SKINS[3], (120, 150, 190), (90, 84, 96), None), filz2=(SKINS[3], (226, 170, 180), (200, 140, 156), None), capx=(SKINS[4], (120, 110, 90), (70, 64, 66), None))
SAIA = ('muc', 'esp', 'tia')
def _seg(im, a, b, c, w): pline(im, [a, b], c, w); circ(im, a, w / 2, c); circ(im, b, w / 2, c)
def _perna(im, hx, hy, s, d, a, dob, c, sk, bota, L=52):
    r = math.radians; k = (hx + d * L * s * math.sin(r(a)), hy + L * s * math.cos(r(a))); q = (k[0] + d * L * s * math.sin(r(a - dob)), k[1] + L * s * math.cos(r(a - dob)))
    _seg(im, (hx, hy), k, c, 25 * s); _seg(im, k, q, c if bota else mix(c, sk, 0), 22 * s); pc = bota or mix(sk, INK, .15); ell(im, (q[0] + d * 9 * s, q[1] + 3 * s), 21 * s, 9 * s, pc, -d * 0)
    if bota: _seg(im, lp2(k, q, .45), q, pc, 23 * s)
def fg(im, x, y, s=1.0, quem='pai', act='pe', d=1, t=0.0, mood='neutro', mono=None, sem_perna=False):
    """gente de corpo inteiro (pés em y, cerca de 290 s de altura). act: pe corre anda aponta punho enxada cesto abraca cav mic livro bandeja; mood: neutro medo triste riso raiva firme fala"""
    sk, c, pc, hat = FG[quem]; hair = (30, 22, 24) if quem != 'cor' else (206, 200, 196)
    if quem in ('band', 'esp', 'cap2'): hair = (70, 46, 34)
    if quem == 'avo': hair = (190, 188, 190)
    if mono: sk = c = pc = hair = mono; hat = mix(mono, INK, .14) if hat else None
    dk = mix(sk, INK, .14); bota = mix(mono, INK, .2) if mono else {'cap': (40, 30, 28), 'cap2': (40, 30, 28), 'cap3': (40, 30, 28), 'capz': (56, 42, 36), 'cor': (24, 20, 24), 'band': (62, 42, 30), 'jov': WHITE, 'jov2': (230, 90, 70), 'rap': WHITE, 'prof': (60, 40, 32)}.get(quem)
    run = act == 'corre'; walk = act == 'anda'; ph = t * (10 if run else 6); bob = (9 * abs(math.sin(ph)) if run else 4 * abs(math.sin(ph)) if walk else 1.6 * math.sin(t * 2 + x * .01)) * s; hx, hy = x, y - 112 * s - bob * (1 if run or walk else 0); ln = (26 if run else 6 if walk else 0) * s * d; sx, sy = hx + ln, hy - 92 * s - (0 if run or walk else bob * .5)
    if quem in SAIA:
        sw = 8 * math.sin(ph) * s if run or walk else 3 * math.sin(t * 1.8) * s; [ell(im, (x + e * 17 * s + (12 * math.sin(ph + e) * s if run else 0), y - 4 * s), 18 * s, 8 * s, bota or dk) for e in (-1, 1)]; poly(im, [(hx - 34 * s, hy - 8 * s), (hx + 34 * s, hy - 8 * s), (x + (62 if quem != 'esp' else 84) * s + sw, y - 10 * s), (x - (62 if quem != 'esp' else 84) * s + sw, y - 10 * s)], pc)
        if quem == 'muc': poly(im, [(hx - 20 * s, hy - 8 * s), (hx + 20 * s, hy - 8 * s), (x + 34 * s + sw, y - 34 * s), (x - 34 * s + sw, y - 34 * s)], WHITE if not mono else mono)
    elif not sem_perna:
        for k in (1, 0):
            if run: a = 42 * math.sin(ph + k * math.pi); b = 12 + 62 * max(0, math.cos(ph + k * math.pi + .5))
            elif walk: a = 22 * math.sin(ph + k * math.pi); b = 6 + 26 * max(0, math.cos(ph + k * math.pi + .4))
            else: a = (5 if k else -5) * d; b = 0
            _perna(im, hx + (k - .5) * (20 if run or walk else 36) * s, hy, s, d, a, b, mix(pc, INK, .16 * k), sk, bota)
    def braco(e, pts, atras=False):
        p = [(sx + e * 30 * s, sy + 16 * s)] + [(sx + a * s, sy + b * s) for a, b in pts]; cc = mix(c, INK, .14 if atras else .07); _seg(im, p[0], p[1], cc, 23 * s); _seg(im, p[1], p[2], cc if quem in ('cor', 'esp', 'cap', 'cap2', 'cap3', 'band', 'rap') or mono else dk, 18 * s); circ(im, p[2], 11 * s, sk if not mono else mono); return p[2]
    if run: q = math.sin(ph); braco(-d, [(-d * 34 - d * 26 * q, 58), (d * 4 - d * 40 * q, 66 - 18 * abs(q))], True)
    elif walk: q = math.sin(ph); braco(-d, [(-d * 36 - d * 10 * q, 54), (-d * 30 - d * 26 * q, 100)], True)
    elif act == 'abraca': braco(-d, [(-d * 40, 52), (d * 6, 78)], True)
    elif act in ('livro', 'bandeja', 'cesto'): pass
    elif act == 'cav': braco(-d, [(-d * 16, 54), (d * 34, 62)], True)
    else: braco(-1, [(-46, 52), (-40, 98)] if act != 'cintura' else [(-66, 44), (-30, 76)])
    poly(im, [(sx - 36 * s, sy + 10 * s), (sx - 24 * s, sy), (sx + 24 * s, sy), (sx + 36 * s, sy + 10 * s), (hx + 30 * s, hy + 8 * s), (hx - 30 * s, hy + 8 * s)], c); rrect(im, sx - 38 * s, sy - 2 * s, sx + 38 * s, sy + 34 * s, 17 * s, c)
    if not mono:
        if quem in ('pai', 'filho', 'avo'): poly(im, [(sx - 13 * s, sy - 3 * s), (sx + 13 * s, sy - 3 * s), (sx + 2 * s, sy + 34 * s)], sk); line(im, (hx - 29 * s, hy - 2 * s), (hx + 29 * s, hy - 2 * s), (120, 84, 54), 7 * s)
        if quem in ('cap', 'cap2', 'cap3', 'capz'): line(im, (sx - 30 * s, sy + 4 * s), (hx + 28 * s, hy - 4 * s), (46, 32, 26), 9 * s); line(im, (hx - 30 * s, hy - 2 * s), (hx + 30 * s, hy - 2 * s), (46, 32, 26), 9 * s)
        if quem == 'cor': poly(im, [(sx - 11 * s, sy), (sx + 11 * s, sy), (hx, hy - 20 * s)], WHITE); [poly(im, [(sx, sy + 14 * s), (sx + e * 18 * s, sy + 5 * s), (sx + e * 18 * s, sy + 24 * s)], (150, 34, 48)) for e in (-1, 1)]; pline(im, [(hx + 4 * s, hy - 34 * s), (hx + 18 * s, hy - 24 * s), (hx + 30 * s, hy - 36 * s)], GOLD, 4 * s)
        if quem == 'esp': [circ(im, (sx + 22 * s * math.cos(a), sy + 6 * s + 14 * s * math.sin(a)), 6 * s, WHITE) for a in np.linspace(0, math.pi, 7)]
        if quem == 'band': [line(im, (sx - 28 * s, sy + (18 + 20 * k) * s), (sx + 28 * s, sy + (18 + 20 * k) * s), mix(c, INK, .25), 4 * s) for k in range(4)]; line(im, (hx - 30 * s, hy - 2 * s), (hx + 30 * s, hy - 2 * s), (46, 32, 26), 10 * s)
        if quem == 'rap': pline(im, [(sx - 20 * s, sy), (sx, sy + 40 * s), (sx + 20 * s, sy)], YELLOW, 5 * s); circ(im, (sx, sy + 44 * s), 8 * s, YELLOW)
        if quem == 'jov': rrect(im, sx - 14 * s, sy + 34 * s, sx + 14 * s, sy + 58 * s, 5, (230, 90, 60))
        if quem == 'ind': [circ(im, (sx + 24 * s * math.cos(a), sy + 4 * s + 26 * s * math.sin(a)), 5 * s, (RED, YELLOW, WHITE)[j % 3]) for j, a in enumerate(np.linspace(0, math.pi, 9))]
    # cabeça
    kx, ky = sx + ln * .35 + 2 * d * s, sy - 40 * s; r_ = (34 if quem != 'filho' else 40) * s; rrect(im, kx - 10 * s, ky + 16 * s, kx + 10 * s, sy + 8 * s, 6 * s, dk if not mono else mono); circ(im, (kx - d * 30 * s, ky + 3 * s), 7 * s, dk)
    if quem in ('pai', 'filho', 'avo', 'jov', 'jov2', 'cap3'): [circ(im, (kx + r_ * .84 * math.cos(a), ky - 6 * s + r_ * .84 * math.sin(a)), 13 * s, hair) for a in np.linspace(math.pi * .94, math.pi * 2.06, 9)]
    if quem in ('esp',): circ(im, (kx, ky - 34 * s), 17 * s, hair); circ(im, (kx, ky - 6 * s), r_ * 1.08, hair)
    if quem == 'ind': rrect(im, kx - r_ * 1.02, ky - r_, kx + r_ * 1.02, ky + 26 * s, 24 * s, hair)
    circ(im, (kx, ky), r_, sk); poly(im, [(kx + r_ * 1.02 * math.cos(a), ky - 6 * s + r_ * .95 * math.sin(a)) for a in np.linspace(math.pi, 2 * math.pi, 16)] + ([(kx + 14 * s, ky - 18 * s), (kx - 14 * s, ky - 18 * s)]), hair)
    if quem in ('muc', 'tia'): poly(im, [(kx + r_ * 1.08 * math.cos(a), ky - 7 * s + r_ * 1.05 * math.sin(a)) for a in np.linspace(math.pi, 2 * math.pi, 16)], WHITE if quem == 'muc' else (232, 170, 60)); circ(im, (kx + d * 4 * s, ky - 40 * s), 14 * s, WHITE if quem == 'muc' else (232, 170, 60)); line(im, (kx - r_, ky - 9 * s), (kx + r_, ky - 9 * s), mix(WHITE, INK, .2), 4 * s)
    ex = kx + d * 6 * s; bl = t % 3.9 < .12 and not mono; E = INK if not mono else mix(mono, INK, .5)
    for e in (-1, 1):
        cx = ex + e * 12 * s
        if bl or mood == 'riso': arc(im, (cx, ky + 3 * s), 6 * s, 5 * s, *((180, 360) if mood == 'riso' else (0, 180)), E, 3.4 * s)
        else:
            if mood == 'medo' and not mono: circ(im, (cx, ky), 7 * s, WHITE)
            circ(im, (cx + d * 1.5 * s, ky), 4.4 * s, E)
        sl = {'raiva': 5, 'firme': 2, 'medo': -5, 'triste': -5}.get(mood, 0) * s; line(im, (cx - e * 7 * s, ky - 13 * s + sl), (cx + e * 8 * s, ky - 13 * s - sl * .6), hair if not mono else E, 4 * s)
    m = (ex, ky + 17 * s)
    if mood == 'fala': ell(im, m, 8 * s, (2 + 5 * abs(math.sin(t * 9))) * s, (110, 32, 40))
    elif mood == 'medo': ell(im, m, 6 * s, 6 * s, (110, 32, 40))
    elif mood == 'riso': arc(im, (m[0], m[1] - 5 * s), 11 * s, 8 * s, 15, 165, E, 4 * s)
    elif mood in ('triste', 'raiva'): arc(im, (m[0], m[1] + 5 * s), 9 * s, 6 * s, 200, 340, E, 3.6 * s)
    else: line(im, (m[0] - 8 * s, m[1]), (m[0] + 8 * s, m[1]), E, 3.6 * s)
    if quem in ('cor', 'band', 'cap2') : v = hair; poly(im, [(ex - 16 * s, ky + 13 * s), (ex, ky + 7 * s), (ex + 16 * s, ky + 13 * s), (ex + 10 * s, ky + 15 * s), (ex - 10 * s, ky + 15 * s)], v)
    if quem == 'band': poly(im, [(ex - 20 * s, ky + 14 * s), (ex + 20 * s, ky + 14 * s), (ex + 4 * s, ky + 44 * s), (ex - 8 * s, ky + 44 * s)], hair); line(im, (ex - 7 * s, ky + 18 * s), (ex + 7 * s, ky + 18 * s), E, 3 * s)
    if quem == 'prof': [circ(im, (ex + e * 13 * s, ky), 11 * s, (40, 34, 60), max(1, 2.4 * s)) for e in (-1, 1)]
    if hat:
        hc = hat
        if quem == 'rap': poly(im, [(kx + r_ * 1.08 * math.cos(a), ky - 9 * s + r_ * 1.02 * math.sin(a)) for a in np.linspace(math.pi, 2 * math.pi, 16)], hc); rrect(im, kx if d > 0 else kx - 52 * s, ky - 16 * s, kx + 52 * s if d > 0 else kx, ky - 6 * s, 5 * s, mix(hc, INK, .2))
        else: w_ = 62 if quem != 'cor' else 54; ell(im, (kx, ky - 19 * s), w_ * s, 10 * s, hc, -d * 3); rrect(im, kx - 29 * s, ky - 56 * s, kx + 29 * s, ky - 18 * s, 13 * s, hc); line(im, (kx - 29 * s, ky - 24 * s), (kx + 29 * s, ky - 24 * s), mix(hc, INK, .45), 7 * s)
    # braço da frente
    if run: q = math.sin(ph); braco(d, [(d * 34 + d * 20 * q, 58), (d * 58 + d * 30 * q, 34 - 18 * q)])
    elif walk: q = math.sin(ph); braco(d, [(d * 36 + d * 10 * q, 54), (d * 38 + d * 26 * q, 100)])
    elif act == 'aponta': braco(d, [(d * 66, 26), (d * 108, 8 + 3 * math.sin(t * 3))])
    elif act == 'punho': h = braco(d, [(d * 56, -10), (d * 54, -74 + 4 * math.sin(t * 4))]); circ(im, h, 14 * s, sk if not mono else mono)
    elif act == 'abraca': braco(d, [(d * 48, 48), (d * 60, 92)])
    elif act == 'cav': braco(d, [(d * 34, 50), (d * 52, 62)])
    elif act == 'enxada':
        z = abs(math.sin(t * 2.2 + x)); h = (sx + d * 74 * s, sy + (40 - 50 * z) * s); a, b = (sx + d * 40 * s, sy + 90 * s), (sx + d * 130 * s, sy - (10 + 80 * z) * s); line(im, a, b, (134, 92, 58), 8 * s); line(im, b, (b[0] + d * 30 * s, b[1] + 22 * s), SILVER, 15 * s); braco(d, [(d * 54, 50), (d * 72, 56 - 34 * z)]); braco(-d, [(d * 10, 58), (d * 46, 82)])
    elif act == 'cesto': [braco(e, [(e * 56, -14), (e * 40, -78)]) for e in (-1, 1)]; poly(im, [(sx - 66 * s, sy - 128 * s), (sx + 66 * s, sy - 128 * s), (sx + 46 * s, sy - 76 * s), (sx - 46 * s, sy - 76 * s)], (190, 138, 78)); [circ(im, (sx + a * s, sy - 130 * s), 13 * s, (180, 40, 44)) for a in (-44, -22, 0, 22, 44)]
    elif act == 'bandeja': [braco(e, [(e * 42, 54), (d * 30 + e * 20, 62)]) for e in (-1, 1)]; ell(im, (sx + d * 34 * s, sy + 54 * s), 52 * s, 9 * s, SILVER); rrect(im, sx + d * 34 * s - 18 * s, sy + 20 * s, sx + d * 34 * s + 18 * s, sy + 52 * s, 9 * s, WHITE)
    elif act == 'livro': [braco(e, [(e * 48, 52), (e * 22, 64)]) for e in (-1, 1)]; poly(im, [(sx - 44 * s, sy + 34 * s), (sx, sy + 46 * s), (sx + 44 * s, sy + 34 * s), (sx + 44 * s, sy + 82 * s), (sx, sy + 94 * s), (sx - 44 * s, sy + 82 * s)], RED); line(im, (sx, sy + 46 * s), (sx, sy + 94 * s), WHITE, 4 * s)
    elif act == 'mic': h = braco(d, [(d * 54, 34), (d * 26, -8)]); line(im, (h[0], h[1] + 16 * s), (h[0] - d * 4 * s, h[1] - 18 * s), INK, 11 * s); circ(im, (h[0] - d * 5 * s, h[1] - 24 * s), 12 * s, SILVER)
    else: braco(1, [(46, 52), (40, 98)])
def cavg(im, x, y, s=1.0, d=1, t=0.0, quem='cap', c=(110, 68, 44), mood='raiva', gal=1.0):
    """capitão do mato a cavalo (cascos em y)"""
    ph = t * 9; b = 12 * math.sin(ph) * s * gal; bx, by = x, y - 150 * s + b; f = lambda a, z: (bx + d * a * s, by + z * s); dk = mix(c, INK, .28); mr = (44, 28, 26)
    for k, (a0, z0, p) in enumerate(((-86, 26, 0), (76, 26, .9), (-70, 30, math.pi), (92, 30, math.pi + .9))):
        a = (34 * math.sin(ph + p) * gal) if gal else (4 if k % 2 else -4); cc = dk if k < 2 else c; h = f(a0, z0); r = math.radians; L = 62 * s; dob = (14 + 46 * max(0, math.cos(ph + p))) * gal * (1 if a0 < 0 else -1) * -1; kn = (h[0] + d * L * math.sin(r(a)), h[1] + L * math.cos(r(a))); ft = (kn[0] + d * L * math.sin(r(a + dob)), min(y, kn[1] + L * math.cos(r(a + dob)))); _seg(im, h, kn, cc, 27 * s); _seg(im, kn, ft, cc, 17 * s); rrect(im, ft[0] - 11 * s, ft[1] - 7 * s, ft[0] + 11 * s, ft[1] + 7 * s, 3, INK)
    pline(im, [f(-118, -16), f(-160, -6 + 12 * math.sin(ph)), f(-196, 34 + 16 * math.sin(ph + 1))], mr, 22 * s); ell(im, (bx, by), 128 * s, 54 * s, c); poly(im, [f(70, -34), f(116, 22), f(168, -78), f(134, -118)], c); [circ(im, f(118 - 13 * k, -122 + 22 * k), 15 * s, mr) for k in range(6)]
    ell(im, f(176, -98), 44 * s, 23 * s, c, d * 32); ell(im, f(204, -80), 17 * s, 15 * s, dk); circ(im, f(168, -108), 5 * s, INK); poly(im, [f(138, -118), f(146, -150), f(160, -122)], c); pline(im, [f(196, -84), f(120, -52), f(40, -78)], (60, 40, 30), 5 * s); rrect(im, bx - 44 * s, by - 62 * s, bx + 44 * s, by - 36 * s, 12 * s, (124, 40, 40))
    if quem: fg(im, bx, by - 52 * s + 112 * s, s, quem, 'cav', d, t, mood, sem_perna=True); pc = FG[quem][2]; k = f(34, -2); _seg(im, f(2, -46), k, pc, 28 * s); _seg(im, k, f(22, 54), (40, 30, 28), 24 * s); ell(im, f(32, 60), 22 * s, 9 * s, (40, 30, 28))
def casagz(im, x, y, s=1.0, luz=False):
    """casa-grande (base em y)"""
    j = (255, 214, 120) if luz else (70, 110, 150); w = 250; rrect(im, x - w * s, y - 210 * s, x + w * s, y - 50 * s, 3, CAL_); rrect(im, x - w * s, y - 56 * s, x + w * s, y, 0, (176, 160, 140)); poly(im, [(x - (w + 34) * s, y - 204 * s), (x - (w - 60) * s, y - 296 * s), (x + (w - 60) * s, y - 296 * s), (x + (w + 34) * s, y - 204 * s)], TELHA_)
    [line(im, (x - (w - 50 - 0) * s + k * 40 * s, y - 292 * s), (x - (w + 24) * s + k * 55 * s, y - 208 * s), mix(TELHA_, INK, .25), 4 * s) for k in range(1, 10)]
    for k in range(6):
        if k in (2,): continue
        a = x + (-205 + 82 * k) * s; rrect(im, a - 23 * s, y - 180 * s, a + 23 * s, y - 100 * s, 3, (46, 84, 132)); rrect(im, a - 16 * s, y - 173 * s, a + 16 * s, y - 106 * s, 2, j); line(im, (a, y - 173 * s), (a, y - 106 * s), (46, 84, 132), 4 * s)
    a = x - 41 * s; rrect(im, a - 28 * s, y - 182 * s, a + 28 * s, y - 54 * s, 3, (46, 84, 132)); rrect(im, a - 4 * s, y - 176 * s, a + 4 * s, y - 56 * s, 0, (30, 56, 92)); [rrect(im, a - (34 + 12 * k) * s, y - (54 - 14 * k) * s, a + (34 + 12 * k) * s, y - (40 - 14 * k) * s, 0, mix((214, 200, 180), INK, .07 * k)) for k in range(4)]
    [rrect(im, x + e * (w - 8) * s - 8 * s, y - 210 * s, x + e * (w - 8) * s + 8 * s, y - 50 * s, 2, (214, 200, 180)) for e in (-1, 1)]
def senz(im, x, y, s=1.0, luz=False, n=5):
    """senzala: construção baixa e comprida, muitas portas, quase sem janela (base em y)"""
    w = 60 * n; rrect(im, x - w * s, y - 104 * s, x + w * s, y, 0, (150, 108, 78)); [circ(im, (x + a * s, y - b * s), 4 * s, (126, 88, 62)) for a, b in ((i * 47 % (2 * w - 40) - w + 20, 14 + i * 31 % 82) for i in range(34))]; poly(im, [(x - (w + 22) * s, y - 96 * s), (x - (w - 26) * s, y - 160 * s), (x + (w - 26) * s, y - 160 * s), (x + (w + 22) * s, y - 96 * s)], (120, 84, 58)); [line(im, (x - (w - 20) * s + k * 34 * s, y - 158 * s), (x - (w + 14) * s + k * 37 * s, y - 99 * s), (98, 66, 46), 4 * s) for k in range(int(w / 17))]
    [(rrect(im, x + (-w + 60 + 120 * k) * s - 22 * s, y - 76 * s, x + (-w + 60 + 120 * k) * s + 22 * s, y, 0, (44, 28, 26)), circ(im, (x + (-w + 60 + 120 * k) * s, y - 28 * s), 7 * s, (255, 170, 80)) if luz and k % 2 else None) for k in range(n)]
@lru_cache(8)
def _faz(k, casas):
    c1, c2, m1, m2, ch = (((110, 176, 214), (250, 226, 178), (112, 150, 96), (78, 122, 74), (176, 124, 78)), ((92, 44, 76), (246, 146, 82), (96, 66, 74), (70, 52, 58), (116, 70, 56)), ((12, 16, 44), (44, 48, 92), (28, 40, 66), (20, 30, 50), (32, 32, 48)))[k]; im = np.ascontiguousarray(grad_(c1, c2)); _morro(im, 560, 150, .0024, m1, .8); _morro(im, 640, 110, .0036, m2, 2.4); bgfill_(im, ch, 740)
    if k == 1: circ(im, (980, 500), 90, (255, 214, 140)); _morro(im, 640, 110, .0036, m2, 2.4); bgfill_(im, ch, 740)
    for r in range(4): [circ(im, (px, 648 + 26 * r + 8 * math.sin(px * .01)), 9 + 2.4 * r, mix(m2, INK, .25 + .05 * r)) for px in range(700, 1240, 30 + 5 * r)]
    [ell(im, (px, 800 + (px * 7) % 210), 60, 5, mix(ch, INK, .1)) for px in range(30, W, 110)]
    if casas: casagz(im, 410, 740, 1.15, k == 2); senz(im, 1500, 750, 1.05, k == 2)
    return im
def fazenda(im, t=0.0, k=0, casas=True):
    im[:] = _faz(k, casas)
    if k == 2: estrelas_(im, t, 70, 420); circ(im, (980, 190), 52, (236, 234, 214)); circ(im, (1000, 178), 46, (24, 28, 60))
def matan(im, t=0.0, v=0.0, luz=0.0):
    """mata à noite com rolagem lateral (v = deslocamento em px)"""
    im[:] = grad_((10, 14, 38), (30, 48, 66)); circ(im, (1480, 200), 74, (232, 232, 214)); circ(im, (1480, 200), 100, (60, 70, 100), 3)
    for q, (n, c, w, y0) in enumerate(((13, (24, 40, 58), 30, 760), (9, (16, 28, 44), 52, 800))):
        P_ = W + 400
        for i in range(n): x = (i * P_ / n + 60 * math.sin(i * 5.1) - v * (.35 + .45 * q)) % P_ - 200; line(im, (x, -10), (x + 14 * math.sin(i), y0 + 20), c, w); [ell(im, (x + a, b), 120 + 30 * q, 60, c, r) for a, b, r in ((-70, 60 + 20 * (i % 3), 20), (80, 30 + 30 * (i % 2), -15))]
    bgfill_(im, (12, 20, 30), 790)
    for i in range(26): x = (i * 90 - v) % (W + 200) - 100; [line(im, (x, 800), (x + a, 760 - 10 * (i % 3)), (22, 40, 48), 6) for a in (-18, 0, 18)]
def elo_(im, x, y, w, h, c, th, q=0.0):
    """um elo; q = quanto quebrou"""
    if q <= .01: rrect(im, x - w / 2, y - h / 2, x + w / 2, y + h / 2, h / 2, mix(c, INK, .45), th + 8); rrect(im, x - w / 2, y - h / 2, x + w / 2, y + h / 2, h / 2, c, th); return
    for e in (-1, 1):
        g = 26 * q; pts = [(x + e * (w / 2 - h / 2 + h / 2 * math.sin(a)) + e * g, y - h / 2 * math.cos(a) + 12 * q * e) for a in np.linspace(0, math.pi, 14)]; pts = [(x + e * (6 + g), pts[0][1])] + pts + [(x + e * (6 + g), pts[-1][1])]; pline(im, pts, mix(c, INK, .45), th + 8); pline(im, pts, c, th)
def chainz(im, x, y, s, n, quebr, t=0.0, qn=1.0, cs=None):
    """corrente de n elos; os primeiros `quebr` estão quebrados; qn = quanto o último deles já abriu"""
    st = 150 * s
    for k in range(n):
        cx = x + (k - (n - 1) / 2) * st; q = 1.0 if k < quebr - 1 else qn if k == quebr - 1 else 0.0; c = (cs[k] if cs and q > 0 else (150, 158, 172)); dy = 5 * math.sin(t * 2 + k) * s
        elo_(im, cx, y + dy, 176 * s, 84 * s, mix((150, 158, 172), c, q), max(6, 22 * s), eo(q))
        if k == quebr - 1 and 0 < qn < 1: [line(im, (cx + 40 * s * math.cos(a), y + 40 * s * math.sin(a)), (cx + (50 + 70 * qn) * s * math.cos(a), y + (50 + 70 * qn) * s * math.sin(a)), YELLOW, 6 * s) for a in np.linspace(0, 6.28, 9)[:-1]]
def placa(im, x, y, s, l1, l2, c=(30, 110, 80)):
    [rrect(im, x + e * 170 * s - 9 * s, y, x + e * 170 * s + 9 * s, y + 330 * s, 2, SILVER) for e in (-1, 1)]; rrect(im, x - 290 * s, y - 130 * s, x + 290 * s, y + 90 * s, 16 * s, WHITE); rrect(im, x - 280 * s, y - 120 * s, x + 280 * s, y + 80 * s, 12 * s, c); T(im, l1, x, y - 62 * s, int(48 * s), WHITE, 'bold'); T(im, l2, x, y + 16 * s, int(80 * s), WHITE, 'anton', maxw=int(520 * s))
def estatua(im, x, y, s=1.0, q=1.0, quem='band', act='aponta'):
    g = (150, 156, 160); rrect(im, x - 120 * s, y - 130 * s, x + 120 * s, y, 4, (112, 110, 116)); rrect(im, x - 142 * s, y - 24 * s, x + 142 * s, y, 3, (92, 90, 98)); rrect(im, x - 134 * s, y - 144 * s, x + 134 * s, y - 124 * s, 3, (136, 134, 140))
    if quem and q > .02: layer(im, q, lambda v: fg(v, x, y - 144 * s, s * 1.05, quem, act, 1, 0, 'firme', mono=g))
def fita(im, x, y, w, h, t, c=CYAN, sel=None, qs=1.0):
    """onda de áudio; sel = (a, b) trecho destacado (0 a 1)"""
    rrect(im, x - w / 2, y - h / 2, x + w / 2, y + h / 2, 18, DARK); rrect(im, x - w / 2, y - h / 2, x + w / 2, y + h / 2, 18, c, 4); n = int(w / 22)
    for k in range(n):
        q = (k + .5) / n; a = (.2 + .8 * abs(math.sin(k * 1.7) * math.cos(k * .43))) * (h * .36) * (.8 + .2 * math.sin(t * 5 + k)); on = sel and sel[0] <= q <= sel[1]; line(im, (x - w / 2 + w * q, y - a), (x - w / 2 + w * q, y + a), YELLOW if on and qs > .5 else c, 10)
    if sel and qs > .02: rrect(im, x - w / 2 + w * sel[0], y - h / 2 - 12, x - w / 2 + w * sel[1], y + h / 2 + 12, 10, YELLOW, 7)
def tesourao(im, x, y, s=1.0, a=0.0): [(circ(im, xf([(e * 26, 60)], x, y, s, a + e * 12)[0], 22 * s, RED, 9 * s), line(im, xf([(e * 16, 38)], x, y, s, a + e * 12)[0], xf([(-e * 6, -70)], x, y, s, a + e * 12)[0], SILVER, 13 * s)) for e in (-1, 1)]
def mundo2(im, t, x=960, a=None, b=None):
    """tela dividida: a(v) à esquerda e b(v) à direita (cada um desenha no quadro inteiro)"""
    v1, v2 = im.copy(), im.copy(); a(v1); b(v2); im[:, :x] = v1[:, :x]; im[:, x:] = v2[:, x:]; line(im, (x, 0), (x, 860), WHITE, 10)
def periferia(im, t=0.0, k=0):
    """periferia de hoje, à noite"""
    im[:] = grad_((26, 24, 62), (120, 62, 92)); estrelas_(im, t, 40, 300); comunidade(im, 960, 760, 1.5); comunidade(im, 330, 780, 1.0); comunidade(im, 1590, 780, 1.0); bgfill_(im, (44, 40, 58), 760); [rrect(im, x, 806, x + 110, 814, 3, (200, 180, 90)) for x in range(40, W, 260)]
