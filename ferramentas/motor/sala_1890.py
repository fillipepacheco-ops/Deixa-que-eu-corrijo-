# Desenhos de casa e teatro do século 19 (feitos para "Plebiscito", PAS 2): sala, gente de época (pe), cadeira de balanço, mesa, jornal, gaiola, cortinas, palco, dicionário, quarto, urna, balões de fala.
# Uso: colar no scenes.py da obra, depois dos imports. Servem para Machado de Assis, Cancros Sociais, Escola de Mulheres, A Casa dos Mortos.
VINHO, VINHO2, OURO, PAPEL, TINTA = (128, 24, 40), (92, 14, 30), (232, 184, 86), (250, 241, 220), (44, 28, 36)
# ---------- desenhos da obra ----------
@lru_cache(4)
def _sala(porta=0):
    """sala de jantar de 1890: papel de parede, lambri, assoalho, porta do quarto, retrato, relógio e janela"""
    im = np.zeros((H, W, 3), np.uint8); im[:] = (54, 104, 98)
    for x in range(0, W, 96):
        rrect(im, x, 0, x + 48, 620, 0, (60, 114, 106))
        for y in range(60, 620, 120): k = (x // 96) % 2 * 60; circ(im, (x + 72, y + k), 9, (96, 150, 130)); [ell(im, (x + 72 + dx, y + k + dy), 11, 6, (82, 136, 120), r) for dx, dy, r in ((-14, 10, 40), (14, 10, -40), (0, -16, 90))]
    bgfill(im, (112, 70, 48), 600, 800); bgfill(im, (150, 98, 66), 592, 612)
    for x in range(20, W, 190): rrect(im, x, 640, x + 160, 780, 6, (96, 58, 40)); rrect(im, x + 14, 654, x + 146, 766, 4, (124, 78, 54))
    bgfill(im, (164, 108, 68), 800, H)
    for y in range(836, H, 44): line(im, (0, y), (W, y), (142, 90, 56), 3)
    for k in range(-8, 30): line(im, (960 + (k * 90 - 960) * .8, 800), (960 + (k * 90 - 960) * 1.5, H), (142, 90, 56), 2)
    ell(im, (960, 960), 820, 110, (140, 46, 54)); ell(im, (960, 960), 780, 96, (172, 66, 66)); ell(im, (960, 960), 640, 72, (140, 46, 54))
    rrect(im, 640, 210, 890, 800, 6, (92, 54, 36)); rrect(im, 660, 230, 870, 800, 4, (24, 16, 22))
    if not porta:
        rrect(im, 660, 230, 870, 800, 4, (146, 92, 58)); [rrect(im, 684, y0, 846, y1, 6, (118, 72, 46)) for y0, y1 in ((260, 480), (520, 770))]; [rrect(im, 700, y0 + 14, 830, y1 - 14, 4, (156, 102, 66)) for y0, y1 in ((260, 480), (520, 770))]; circ(im, (850, 510), 12, OURO)
    ell(im, (1130, 300), 100, 126, OURO); ell(im, (1130, 300), 80, 106, (66, 52, 60)); circ(im, (1130, 276), 36, (210, 168, 134)); poly(im, [(1074, 380), (1090, 326), (1170, 326), (1186, 380), (1130, 404)], (36, 30, 40)); poly(im, [(1094, 284), (1130, 300), (1166, 284), (1150, 330), (1130, 342), (1110, 330)], (190, 186, 188))
    rrect(im, 1330, 150, 1560, 520, 8, (120, 74, 50)); rrect(im, 1350, 170, 1540, 500, 4, (26, 36, 72)); circ(im, (1490, 230), 30, (244, 236, 200)); [circ(im, p, 3, WHITE) for p in ((1380, 210), (1420, 280), (1400, 380), (1500, 340), (1466, 430))]; line(im, (1445, 170), (1445, 500), (120, 74, 50), 10); line(im, (1350, 335), (1540, 335), (120, 74, 50), 10)
    for d, x in ((1, 1320), (-1, 1570)): poly(im, [(x, 130), (x + d * 84, 130), (x + d * 50, 330), (x + d * 10, 540), (x - d * 20, 540)], VINHO)
    rrect(im, 1296, 116, 1594, 140, 10, OURO); return im
def lamp(im, u): x = 1000; line(im, (x, 0), (x, 60), OURO, 7); layer(im, .13, lambda v: circ(v, (x, 130), 210 + 6 * math.sin(u * 5), (255, 220, 130))); poly(im, [(x - 80, 120), (x - 44, 60), (x + 44, 60), (x + 80, 120)], (236, 220, 180)); circ(im, (x, 126), 18, (255, 236, 160))
PE = {'rod': ((228, 180, 142), (72, 56, 62)), 'ber': ((236, 192, 156), (112, 60, 110)), 'man': ((232, 184, 146), (62, 104, 160)), 'men': ((238, 196, 162), (226, 128, 146)), 'art': ((224, 178, 142), (40, 40, 58)), 'eu': ((158, 104, 70), (92, 80, 200)), 'dam': ((180, 124, 86), (70, 84, 80)), 'pro': ((150, 100, 70), (120, 110, 96))}
def pe(im, x, y, s, quem, mood='neutro', t=0.0, dx=0.0, dy=0.0, braco=True):
    """gente de 1890 (busto; base em y+190s). mood: neutro riso fala raiva medo triste dorme pose espanto"""
    sk, c = PE[quem]; dk = mix(sk, INK, .3); y += 2 * s * math.sin(t * 2 + len(quem) + ord(quem[0])); hx, hy = x + 10 * dx * s, y - 92 * s + 8 * dy * s; big = .84 if quem in ('man', 'men') else 1
    HC = {'rod': (74, 56, 48), 'ber': (66, 40, 34), 'man': (52, 34, 30), 'men': (110, 66, 40), 'art': (40, 32, 34), 'eu': (30, 24, 28), 'dam': (30, 24, 26), 'pro': (44, 36, 34)}[quem]
    if quem == 'ber': circ(im, (hx, hy - 88 * s), 38 * s, HC); circ(im, (hx, hy - 88 * s), 38 * s, mix(HC, WHITE, .2), 4 * s)
    if quem == 'men': [(pline(im, [(hx + d * 60 * s, hy + 10 * s), (hx + d * 86 * s, hy + 60 * s), (hx + d * 80 * s, hy + 128 * s)], HC, 30 * s), poly(im, [(hx + d * 80 * s, hy + 128 * s), (hx + d * 80 * s - 26 * s, hy + 112 * s), (hx + d * 80 * s - 26 * s, hy + 146 * s)], RED), poly(im, [(hx + d * 80 * s, hy + 128 * s), (hx + d * 80 * s + 26 * s, hy + 112 * s), (hx + d * 80 * s + 26 * s, hy + 146 * s)], RED)) for d in (-1, 1)]
    wd = 132 * s * big; rrect(im, x - wd, y + 4 * s, x + wd, y + 250 * s, 70 * s, c)
    rrect(im, x - 28 * s, y - 40 * s, x + 28 * s, y + 28 * s, 12 * s, dk)
    if quem in ('rod', 'art'):
        poly(im, [(x - 44 * s, y + 6 * s), (x + 44 * s, y + 6 * s), (x + 24 * s, y + 160 * s), (x - 24 * s, y + 160 * s)], (246, 240, 228)); [poly(im, [(x + d * 40 * s, y + 4 * s), (x + d * 84 * s, y + 20 * s), (x + d * 52 * s, y + 92 * s), (x + d * 14 * s, y + 170 * s)], mix(c, INK, .3)) for d in (-1, 1)]
        g = VINHO if quem == 'rod' else (60, 110, 160); [poly(im, [(x, y + 22 * s), (x + d * 34 * s, y + 6 * s), (x + d * 34 * s, y + 40 * s)], g) for d in (-1, 1)]; circ(im, (x, y + 23 * s), 9 * s, mix(g, INK, .3))
        if quem == 'rod': pline(im, [(x + 24 * s, y + 118 * s), (x + 60 * s, y + 140 * s), (x + 92 * s, y + 118 * s)], OURO, 5 * s)
    if quem == 'ber': [circ(im, (x + 46 * s * math.cos(a), y + 12 * s + 30 * s * math.sin(a)), 13 * s, (246, 238, 226)) for a in np.linspace(0, math.pi, 8)]; circ(im, (x, y + 44 * s), 13 * s, OURO); circ(im, (x, y + 44 * s), 8 * s, (90, 160, 170))
    if quem == 'man': [line(im, (x + d * 44 * s, y + 10 * s), (x + d * 40 * s, y + 190 * s), (232, 226, 210), 12 * s) for d in (-1, 1)]; [poly(im, [(x, y + 26 * s), (x + d * 44 * s, y + 2 * s), (x + d * 50 * s, y + 36 * s)], WHITE) for d in (-1, 1)]
    if quem == 'men': [circ(im, (x + 42 * s * math.cos(a), y + 10 * s + 24 * s * math.sin(a)), 14 * s, WHITE) for a in np.linspace(0, math.pi, 7)]
    if quem == 'eu': [line(im, (x + d * 16 * s, y + 20 * s), (x + d * 20 * s, y + 84 * s), WHITE, 5 * s) for d in (-1, 1)]
    if quem == 'dam': rrect(im, x - 26 * s, y - 12 * s, x + 26 * s, y + 10 * s, 5 * s, WHITE)
    r = 1.06 if quem in ('man', 'men') else 1; [circ(im, (hx + d * 66 * s, hy + 6 * s), 15 * s, sk) for d in (-1, 1)]; ell(im, (hx, hy), 67 * s * r, 76 * s, sk)
    if quem == 'rod': [ell(im, (hx + d * 58 * s, hy - 24 * s), 17 * s, 34 * s, HC, d * 14) for d in (-1, 1)]; [arc(im, (hx, hy - 34 * s), (30 + 12 * k) * s, 42 * s, 215, 325, HC, 4 * s) for k in range(2)]
    elif quem in ('ber', 'men'): poly(im, [(hx + 71 * s * math.cos(a), hy - 10 * s + 70 * s * math.sin(a)) for a in np.linspace(math.pi, 2 * math.pi, 20)] + [(hx + 40 * s, hy - 40 * s), (hx, hy - 58 * s), (hx - 40 * s, hy - 40 * s)], HC)
    elif quem == 'eu': [circ(im, (hx + 64 * s * math.cos(a), hy - 22 * s + 60 * s * math.sin(a)), 25 * s, HC) for a in np.linspace(math.pi, 2 * math.pi, 10)]
    else: poly(im, [(hx + 70 * s * math.cos(a), hy - 12 * s + 68 * s * math.sin(a)) for a in np.linspace(math.pi, 2 * math.pi, 20)] + [(hx + 50 * s, hy - 32 * s), (hx + 6 * s, hy - 46 * s), (hx - 52 * s, hy - 24 * s)], HC)
    ex, ey = 26 * s, hy + 2 * s; bl = t % 3.7 < .13 and mood not in ('dorme', 'pose')
    for d in (-1, 1):
        cx = hx + d * ex + 5 * dx * s
        if mood in ('dorme', 'pose', 'riso') or bl: arc(im, (cx, ey + (0 if mood != 'riso' else 7 * s)), 13 * s, 9 * s, *((0, 180) if mood != 'riso' else (180, 360)), INK, 5 * s)
        else: R_ = 17 if mood in ('espanto', 'medo') else 13; circ(im, (cx, ey), R_ * s, WHITE); circ(im, (cx + 5 * dx * s, ey + 3 * dy * s), (6 if mood in ('espanto', 'medo') else 7.5) * s, INK)
        by = {'espanto': -36, 'medo': -30, 'raiva': -19, 'pose': -34 if d > 0 else -22}.get(mood, -24) * s; sl = {'raiva': 11, 'medo': -9, 'triste': -10}.get(mood, 0) * s; line(im, (cx - d * 15 * s, ey + by + sl), (cx + d * 15 * s, ey + by - sl * .5), HC, (8 if quem in ('rod', 'art') else 5) * s)
    pline(im, [(hx + 4 * dx * s, hy + 4 * s), (hx + (10 + 4 * dx) * s, hy + 24 * s), (hx + (-2 + 4 * dx) * s, hy + 26 * s)], dk, 4 * s); my = hy + 47 * s
    if mood == 'fala': ell(im, (hx, my), 16 * s, (4 + 9 * abs(math.sin(t * 9))) * s, (120, 34, 44))
    elif mood == 'espanto': ell(im, (hx, my), 13 * s, 16 * s, (120, 34, 44))
    elif mood in ('riso',): poly(im, [(hx + 24 * s * math.cos(a), my - 6 * s + 18 * s * math.sin(a)) for a in np.linspace(0, math.pi, 14)], (130, 36, 46))
    elif mood in ('raiva', 'medo', 'triste'): arc(im, (hx, my + 10 * s), 18 * s, 10 * s, 190, 350, INK, 5 * s)
    else: arc(im, (hx, my - 6 * s), 16 * s, 8 * s, 10, 170, INK, 5 * s)
    if quem in ('rod', 'art'): v = 3 * math.sin(t * 9) * s if mood == 'fala' else 0; [poly(im, [(hx, hy + 24 * s + v), (hx + d * 30 * s, hy + 26 * s + v), (hx + d * (62 if quem == 'rod' else 46) * s, hy + (14 if quem == 'rod' else 32) * s + v), (hx + d * 40 * s, hy + 42 * s + v), (hx, hy + 38 * s + v)], HC) for d in (-1, 1)]
    if mood == 'raiva': [layer(im, .3, lambda v, d=d: circ(v, (hx + d * 44 * s, hy + 26 * s), 15 * s, RED)) for d in (-1, 1)]
def cadeira(im, x, y, s, mood, t, palito=False, dx=0.0, rock=1.0, livro_=False):
    """Rodrigues na cadeira de balanço (chão em y)"""
    z = 7 * math.sin(t * 1.7) * rock * s; m = (108, 58, 36); arc(im, (x, y - 190 * s), 230 * s, 180 * s, 48, 132, m, 18 * s); x += z
    [line(im, (x + d * 118 * s, y - 560 * s), (x + d * 128 * s, y - 30 * s), m, 20 * s) for d in (-1, 1)]; rrect(im, x - 132 * s, y - 590 * s, x + 132 * s, y - 520 * s, 26 * s, mix(m, WHITE, .12)); [line(im, (x + k * 40 * s, y - 530 * s), (x + k * 40 * s, y - 260 * s), m, 9 * s) for k in (-2, -1, 0, 1, 2)]
    [(line(im, (x + d * 48 * s, y - 210 * s), (x + d * 60 * s, y - 26 * s), (50, 40, 48), 58 * s), ell(im, (x + d * 72 * s, y - 14 * s), 48 * s, 18 * s, (26, 20, 24))) for d in (-1, 1)]; rrect(im, x - 124 * s, y - 252 * s, x + 124 * s, y - 206 * s, 18 * s, m)
    ell(im, (x, y - 270 * s), 116 * s, 60 * s, (60, 46, 52)); pe(im, x, y - 408 * s, s, 'rod', mood, t, dx); [line(im, (x + d * 128 * s, y - 330 * s), (x + d * 176 * s, y - 300 * s), m, 20 * s) for d in (-1, 1)]
    c = PE['rod'][1]
    for d in (-1, 1):
        if palito and d > 0: h = (x + 26 * s + 5 * math.sin(t * 6) * s, y - 446 * s); pline(im, [(x + 112 * s, y - 370 * s), (x + 150 * s, y - 310 * s), h], mix(c, INK, .15), 38 * s); circ(im, h, 18 * s, PE['rod'][0]); line(im, h, (h[0] - 22 * s, h[1] - 16 * s), (250, 230, 170), 5 * s)
        elif mood == 'pose' and d > 0: h = (x + 170 * s, y - 520 * s + 5 * math.sin(t * 3) * s); pline(im, [(x + 112 * s, y - 370 * s), (x + 182 * s, y - 400 * s), h], mix(c, INK, .15), 38 * s); circ(im, h, 19 * s, PE['rod'][0]); line(im, h, (h[0], h[1] - 44 * s), PE['rod'][0], 13 * s)
        else: h = (x + d * 160 * s, y - 318 * s); pline(im, [(x + d * 112 * s, y - 370 * s), (x + d * 150 * s, y - 340 * s), h], mix(c, INK, .15), 38 * s); circ(im, h, 19 * s, PE['rod'][0])
def mesa(im, x, y, w=560):
    """mesa posta depois do jantar (tampo em y)"""
    [rrect(im, x + d * (w / 2 - 50) - 16, y, x + d * (w / 2 - 50) + 16, y + 200, 6, (96, 54, 36)) for d in (-1, 1)]; poly(im, [(x - w / 2, y), (x + w / 2, y), (x + w / 2 + 24, y + 80), (x - w / 2 - 24, y + 80)], (244, 236, 222)); [circ(im, (x - w / 2 + 6 + k * (w - 12) / 11, y + 80), 14, (244, 236, 222)) for k in range(12)]; rrect(im, x - w / 2 - 6, y - 12, x + w / 2 + 6, y + 10, 8, (255, 250, 240))
    ell(im, (x - 180, y - 6), 62, 13, (200, 214, 226)); ell(im, (x - 180, y - 9), 44, 8, WHITE); rrect(im, x + 150, y - 70, x + 184, y - 6, 8, (150, 190, 210)); rrect(im, x + 196, y - 110, x + 226, y - 6, 9, (66, 110, 72)); rrect(im, x + 203, y - 140, x + 219, y - 104, 4, (66, 110, 72))
def folhad(im, x, y, s, t=0.0, tit='GAZETA'):
    """jornal aberto nas mãos"""
    w = 2 * math.sin(t * 2); [poly(im, [(x, y - 96 * s), (x + d * 150 * s, y - (112 + d * w) * s), (x + d * 150 * s, y + (92 - d * w) * s), (x, y + 108 * s)], PAPEL if d > 0 else mix(PAPEL, INK, .08)) for d in (-1, 1)]; T(im, tit, x - 76 * s, y - 78 * s, max(10, int(30 * s)), TINTA, 'anton'); T(im, '1890', x + 76 * s, y - 80 * s, max(10, int(26 * s)), TINTA, 'anton')
    [line(im, (x + d * 20 * s, y + (-46 + 22 * k) * s), (x + d * 132 * s, y + (-50 + 22 * k) * s), (150, 138, 124), 5 * s) for d in (-1, 1) for k in range(6)]
def gaiola(im, x, y, s, t=0.0):
    line(im, (x, y - 330 * s), (x, y - 170 * s), OURO, 6 * s); arc(im, (x, y - 60 * s), 100 * s, 110 * s, 180, 360, OURO, 7 * s); rrect(im, x - 106 * s, y + 74 * s, x + 106 * s, y + 96 * s, 8 * s, OURO); line(im, (x - 60 * s, y + 20 * s), (x + 60 * s, y + 20 * s), BROWN, 8 * s)
    b = 5 * abs(math.sin(t * 3)) * s; ell(im, (x, y - 16 * s - b), 36 * s, 27 * s, (255, 214, 70), -20); circ(im, (x + 26 * s, y - 44 * s - b), 20 * s, (255, 220, 84)); poly(im, [(x + 42 * s, y - 50 * s - b), (x + 64 * s, y - 43 * s - b), (x + 42 * s, y - 36 * s - b)], ORANGE); circ(im, (x + 31 * s, y - 48 * s - b), 4 * s, INK); poly(im, [(x - 28 * s, y - 8 * s - b), (x - 70 * s, y + 8 * s - b), (x - 28 * s, y + 6 * s - b)], (236, 186, 40))
    for k in range(-4, 5): X = x + k * 25 * s; line(im, (X, y - 60 * s - 110 * s * math.sqrt(max(0, 1 - (k / 4.1) ** 2))), (X, y + 78 * s), OURO, 3 * s)
def cena(im, u, rod='neutro', ber='neutro', man='neutro', men='neutro', palito=False, porta=0, lendo=False, rdx=0.0, bdx=0.0, mdx=0.0, sem_rod=False, rock=1.0):
    im[:] = _sala(porta); lamp(im, u)
    pe(im, 1010, 600, .92, 'man', man, u, mdx, 1 if lendo else 0); pe(im, 1270, 622, .84, 'men', men, u + 1, .8 if men == 'neutro' else mdx); mesa(im, 1120, 720, 620); folhad(im, 1010, 668 if lendo else 708, .8, u) if lendo else None
    gaiola(im, 1790, 470, 1.05, u); rrect(im, 1470, 760, 1700, 1000, 30, (92, 48, 92)); pe(im, 1580, 600, 1.08, 'ber', ber, u + 2, bdx); pline(im, [(1690, 700), (1740, 690), (1752, 600 + 6 * math.sin(u * 5))], PE['ber'][1], 38) if ber == 'neutro' else None; circ(im, (1752, 592 + 6 * math.sin(u * 5)), 19, PE['ber'][0]) if ber == 'neutro' else None
    if not sem_rod: cadeira(im, 380, 960, 1.0, rod, u, palito, rdx, rock)
    else: cadv(im, 380, 960, 1.0, u)
def cadv(im, x, y, s, t):
    """cadeira de balanço vazia"""
    z = 9 * math.sin(t * 2.2) * math.exp(-t * .15) * s; m = (108, 58, 36); arc(im, (x, y - 190 * s), 230 * s, 180 * s, 48, 132, m, 18 * s); x += z; [line(im, (x + d * 118 * s, y - 560 * s), (x + d * 128 * s, y - 30 * s), m, 20 * s) for d in (-1, 1)]; rrect(im, x - 132 * s, y - 590 * s, x + 132 * s, y - 520 * s, 26 * s, mix(m, WHITE, .12)); [line(im, (x + k * 40 * s, y - 530 * s), (x + k * 40 * s, y - 230 * s), m, 9 * s) for k in (-2, -1, 0, 1, 2)]; rrect(im, x - 130 * s, y - 256 * s, x + 130 * s, y - 206 * s, 18 * s, (150, 44, 56)); [line(im, (x + d * 128 * s, y - 340 * s), (x + d * 176 * s, y - 310 * s), m, 20 * s) for d in (-1, 1)]
def fala(im, s, x, y, w, u, at, tip, size=50, c=WHITE):
    """balão de fala com ponta em tip"""
    q = ramp(u, at, .35)
    if q <= 0: return
    sp = rich(s, size, w - 70, 'bold', TINTA, VINHO); h = sp.shape[0] + 46; k = max(.3, back(q))
    def f(v): bx = clamp(tip[0], x - w / 2 + 60, x + w / 2 - 60); sg = 1 if tip[1] > y else -1; poly(v, [(bx - 26, y + sg * (h / 2 - 8)), (bx + 26, y + sg * (h / 2 - 8)), tip], c); rrect(v, x - w / 2 * k, y - h / 2 * k, x + w / 2 * k, y + h / 2 * k, 34, c)
    layer(im, clamp(q * 2), f); blit(im, sp, x, y, clamp(q * 2 - .6))
def pensa(im, s, x, y, w, u, at, de, size=46):
    q = P(u, at)
    def f(v): sp = rich(s, size, w - 80, 'bold', TINTA, VINHO); h = sp.shape[0] + 60; rrect(v, x - w / 2, y - h / 2, x + w / 2, y + h / 2, h / 2, WHITE); [circ(v, lp2((x, y + h / 2), de, a), r, WHITE) for a, r in ((.3, 18), (.62, 12), (.88, 7))]; blit(v, sp, x, y)
    layer(im, q, f)
def letreiro(im, s, x, y, size, c, u, at, maxw=1500):
    """título com placa escura, para ler sobre a sala"""
    q = P(u, at); w = min(maxw, len(s) * size * .47 + 70); layer(im, q * .88, lambda v: rrect(v, x - w / 2, y - size * .66, x + w / 2, y + size * .66, 20, VINHO2)); pop(im, s, x, y, size, c, u, at, maxw=w - 50)
def cortinas(im, q, u=0.0):
    """q 0 fechada, 1 aberta"""
    q = eio(q); w = lerp(970, 150, q)
    for d in (0, 1):
        n = 9
        for k in range(n):
            a, b = w * k / n, w * (k + 1) / n + 1; c = mix(VINHO, VINHO2, k % 2 * .8); z = 5 * math.sin(u * 1.3 + k); pts = [(a, 0), (b, 0), (b + z, H), (a + z, H)]; poly(im, pts if d == 0 else [(W - p, r) for p, r in pts], c)
    for k in range(12): poly(im, [(160 * k + 80 + 84 * math.cos(a), 64 * math.sin(a) + 36) for a in np.linspace(0, math.pi, 12)], VINHO if k % 2 else mix(VINHO, WHITE, .08)); arc(im, (160 * k + 80, 36), 84, 64, 0, 180, OURO, 7)
    bgfill(im, VINHO2, 0, 40); bgfill(im, OURO, 38, 46)
def palcov(im, u, c=(40, 34, 74)):
    im[:] = grad(mix(c, INK, .5), c); bgfill(im, (120, 72, 46), 830, H); [line(im, (0, y), (W, y), (98, 58, 38), 3) for y in range(860, H, 40)]; bgfill(im, (150, 94, 60), 826, 836); layer(im, .13, lambda v: poly(v, [(960, -80), (420, 860), (1500, 860)], (255, 236, 180))); layer(im, .16, lambda v: ell(v, (960, 868), 560, 50, (255, 236, 180)))
def ribalta(im): [ (circ(im, (120 + 210 * k, 1046), 34, OURO), layer(im, .2, lambda v, k=k: circ(v, (120 + 210 * k, 1036), 74, (255, 230, 150)))) for k in range(9)]
def dic(im, x, y, s, u=0.0, aberto=False, brilho=0.0):
    """dicionário"""
    if brilho > 0: layer(im, .3 * brilho, lambda v: circ(v, (x, y), (250 + 10 * math.sin(u * 4)) * s, (255, 226, 130)))
    if aberto: livro(im, x, y, 1.5 * s, VINHO); return
    rrect(im, x - 120 * s, y - 160 * s, x + 128 * s, y + 160 * s, 12 * s, mix(VINHO, INK, .3)); rrect(im, x - 100 * s, y - 146 * s, x + 122 * s, y + 150 * s, 6 * s, PAPEL); rrect(im, x - 128 * s, y - 160 * s, x + 110 * s, y + 160 * s, 12 * s, VINHO); rrect(im, x - 128 * s, y - 160 * s, x - 96 * s, y + 160 * s, 10 * s, VINHO2); rrect(im, x - 74 * s, y - 96 * s, x + 92 * s, y - 14 * s, 6 * s, OURO); T(im, 'DICIO-', x + 9 * s, y - 74 * s, int(36 * s), TINTA, 'anton'); T(im, 'NÁRIO', x + 9 * s, y - 36 * s, int(36 * s), TINTA, 'anton'); T(im, 'A-Z', x + 9 * s, y + 80 * s, int(60 * s), OURO, 'anton')
def frasco_(im, x, y, s):
    """água de flor de laranja"""
    rrect(im, x - 60 * s, y - 70 * s, x + 60 * s, y + 150 * s, 24 * s, (190, 226, 230)); rrect(im, x - 60 * s, y + 0 * s, x + 60 * s, y + 150 * s, 24 * s, (240, 214, 150)); rrect(im, x - 24 * s, y - 120 * s, x + 24 * s, y - 60 * s, 6 * s, (190, 226, 230)); rrect(im, x - 28 * s, y - 154 * s, x + 28 * s, y - 112 * s, 8 * s, (150, 98, 60)); rrect(im, x - 50 * s, y + 20 * s, x + 50 * s, y + 112 * s, 6 * s, WHITE)
    [ell(im, (x + 18 * s * math.cos(a), y + 64 * s + 18 * s * math.sin(a)), 15 * s, 9 * s, (255, 236, 220), math.degrees(a)) for a in np.linspace(0, 5.03, 5)]; circ(im, (x, y + 64 * s), 9 * s, ORANGE)
def quarto(im, u, luz=1.0):
    im[:] = grad((40, 44, 84), (64, 56, 92)); [rrect(im, x, 0, x + 6, 760, 0, (52, 56, 98)) for x in range(40, W, 110)]; bgfill(im, (98, 62, 50), 760); rrect(im, 60, 560, 620, 830, 18, (110, 66, 44)); rrect(im, 60, 400, 110, 830, 14, (110, 66, 44)); rrect(im, 100, 520, 640, 640, 30, (206, 196, 226)); rrect(im, 120, 480, 300, 560, 26, WHITE)
    rrect(im, 860, 620, 1560, 650, 8, (150, 94, 60)); rrect(im, 890, 650, 1530, 850, 8, (118, 72, 46)); [(rrect(im, 920 + 300 * k, 680, 1200 + 300 * k, 760, 6, (142, 90, 58)), circ(im, (1060 + 300 * k, 720), 10, OURO)) for k in range(2)]
def urna(im, x, y, s, u=0.0, v=0.0, c=BLUE, leg='VOTO'):
    rrect(im, x - 130 * s, y - 90 * s, x + 130 * s, y + 130 * s, 14 * s, c); rrect(im, x - 146 * s, y - 116 * s, x + 146 * s, y - 80 * s, 10 * s, mix(c, WHITE, .25)); rrect(im, x - 60 * s, y - 106 * s, x + 60 * s, y - 92 * s, 4 * s, INK); T(im, leg, x, y + 20 * s, int(64 * s), WHITE, 'anton')
    if v > 0: h = lerp(-330, -120, eio(v)) * s; m = max(4, min(120 * s, (-98 * s - h))); rrect(im, x - 50 * s, y + h, x + 50 * s, y + h + m, 4, PAPEL); line(im, (x - 26 * s, y + h + 40 * s), (x + 26 * s, y + h + 40 * s), TINTA, 6 * s) if m > 60 * s else None
def leiz(im, x, y, s, q=1.0, ass=0.0):
    rrect(im, x - 100 * s, y - 130 * s, x + 100 * s, y + 130 * s, 8, PAPEL); T(im, 'LEI', x, y - 88 * s, int(56 * s), TINTA, 'anton'); [line(im, (x - 74 * s, y + (-36 + 28 * k) * s), (x + (74 - 40 * (k == 3)) * s, y + (-36 + 28 * k) * s), (160, 148, 130), 6 * s) for k in range(4)]; layer(im, ass, lambda v: (circ(v, (x + 56 * s, y + 92 * s), 28 * s, RED), circ(v, (x + 56 * s, y + 92 * s), 18 * s, mix(RED, WHITE, .3))))
def cab_(im, x, y, r, t=0.0, c=GREY): circ(im, (x, y - r * 1.4), r, c); rrect(im, x - r * 1.5, y - r * .3, x + r * 1.5, y + r * 3, r, c)
def platx(im, u, c=(22, 18, 34), n=12): [cab_(im, 70 + 160 * k + (40 if j else 0), 1010 - 40 * j + 4 * math.sin(u * 2 + k * 1.7), 44, 0, mix(c, WHITE, .06 * j)) for j in (1, 0) for k in range(n)]
