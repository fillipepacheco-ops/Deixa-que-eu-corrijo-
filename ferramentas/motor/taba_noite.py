# Desenhos de "O canto do Piaga" (PAS 2): o pajé de corpo inteiro (piaga: chama, conta, medo, triste, rede), guerreiros de costas (roda_c), taba em 4 climas (taba), caverna, fantasma de fumaça (fantas),
# tocha, crânio, cobra enroscada (cobrae), coruja no galho, árvores que se dobram (arvv), sol coberto (solneg), lua de sangue (luas), navio-monstro que vira navio (naum), mastro, garças, algema, sílabas que batem (silabas).
# Uso: from base import *; from taba_noite import *. Servem para O último tamoio, Dos canibais, Lei 10.639, textos sobre povos indígenas, navegações e poesia.
from base import *
import engine as _E
PLACA = (8, 12, 34); PLH = (206, 164, 96); URU = (206, 44, 38); PELEP = (160, 98, 62)
def placa(im, s, x, y, size, c, u, at, maxw=1500):
    """título com placa escura, para ler sobre qualquer cenário"""
    q = P(u, at)
    if q <= .02: return
    sp = txt(s, 'anton', size, c); k = min(1, (maxw - 60) / sp.shape[1]); w = sp.shape[1] * k + 64; h = size * k * .72; layer(im, q * .88, lambda v: rrect(v, x - w / 2, y - h, x + w / 2, y + h, 22, PLACA)); pop(im, s, x, y, size, c, u, at, maxw=maxw - 60)
def risco(im, x0, x1, y, q, c=RED, th=13): line(im, (x0, y + 8), (lerp(x0, x1, q), lerp(y + 8, y - 8, q)), c, th) if q > .02 else None
# ---------- cenários ----------
CEUT = [((14, 18, 62), (74, 52, 118)), ((112, 186, 220), (246, 232, 190)), ((36, 10, 34), (150, 40, 48)), ((250, 146, 92), (255, 222, 150))]
@lru_cache(5)
def _taba(k, ocas=True):
    a, b = CEUT[k]; im = np.array(grad(a, b)); r = np.random.RandomState(7); esc = (.55, 0, .6, .18)[k]; tom = ((16, 20, 58), INK, (54, 12, 30), (120, 50, 40))[k]; m = lambda c: mix(c, tom, esc)
    if k in (0, 2): [circ(im, (r.uniform(0, W), r.uniform(0, 460)), r.uniform(1, 3), mix(b, WHITE, .75)) for _ in range(120)]
    for y, h, s, n, c in ((600, 210, .5, 21, (70, 142, 110)), (650, 290, .74, 14, (40, 112, 80)), (690, 340, .95, 9, (24, 84, 60))): [_E.gigante(im, W * (j + .5 + r.uniform(-.3, .3)) / n, y, h * r.uniform(.75, 1.12), s, m(mix(c, (110, 170, 80), r.uniform(0, .2))), m((66, 46, 36))) for j in range(n)]
    c = m((196, 134, 84)); poly(im, [(-10, H + 10), (-10, 690)] + [(x, 690 + 10 * math.sin(x / 190)) for x in range(0, W + 40, 30)] + [(W + 40, H + 10)], c)
    for _ in range(150): p = (r.uniform(0, W), r.uniform(715, H)); ell(im, p, r.uniform(6, 30), r.uniform(2, 7), mix(c, INK if r.rand() < .5 else WHITE, r.uniform(.04, .14)))
    if ocas: [_E.oca(im, x, y, z, m((176, 134, 76))) for x, y, z in ((250, 740, 1.5), (1690, 748, 1.6), (620, 712, .95), (1330, 712, .95))]
    return im
def taba(im, t=0.0, k=0, ocas=True, fogo=None):
    """aldeia: 0 noite, 1 dia, 2 céu de sangue, 3 fim de tarde; fogo = (x, y, s)"""
    im[:] = _taba(k, ocas)
    if fogo:
        x, y, s = fogo; layer(im, .20 + .03 * math.sin(t * 9), lambda v: (ell(v, (x, y + 6), 470 * s, 120 * s, (255, 150, 60)), circ(v, (x, y - 70 * s), 210 * s, (255, 150, 60)))); [line(im, (x - 80 * s, y + e * 12), (x + 80 * s, y - e * 12), (86, 54, 38), 22 * s) for e in (-1, 1)]; _E.fire(im, x, y + 6, 1.5 * s, t)
@lru_cache(2)
def _cav():
    im = np.array(grad((40, 30, 58), (22, 16, 36))); r = np.random.RandomState(3); op = [(1180 + 330 * math.cos(a) * (1 + .06 * math.sin(5 * a)), 420 + 300 * math.sin(a) * (1 + .05 * math.cos(7 * a))) for a in np.linspace(0, 6.28, 60)]
    for _ in range(80): x, y, q = r.uniform(0, W), r.uniform(0, H), r.uniform(50, 170); poly(im, [(x + q * math.cos(a) * r.uniform(.7, 1.1), y + q * .7 * math.sin(a) * r.uniform(.7, 1.1)) for a in np.linspace(0, 6.28, 9)], mix((44, 34, 62), (70, 54, 84) if r.rand() < .4 else (18, 12, 30), r.uniform(.2, .8)))
    poly(im, op, (22, 26, 74)); poly(im, op, (84, 66, 104), 16); [circ(im, (1180 + r.uniform(-270, 270), 400 + r.uniform(-200, 120)), r.uniform(1.5, 3.6), WHITE) for _ in range(40)]
    m = np.zeros((H, W), np.uint8); cv2.fillPoly(m, [np.array(op, np.int32)], 255); v = im.copy(); [_E.gigante(v, x, 760, h, .7, (18, 48, 58), (18, 26, 40)) for x, h in ((930, 230), (1060, 270), (1190, 210), (1310, 280), (1430, 220))]; im[m > 0] = v[m > 0]
    poly(im, [(-10, H + 10), (-10, 800)] + [(x, 780 + 22 * math.sin(x / 160) + 9 * math.sin(x / 47)) for x in range(0, W + 40, 24)] + [(W + 40, H + 10)], (52, 40, 60)); [_E.poly(im, [(x, 0), (x + 60, 0), (x + 30, h)], (34, 26, 48)) for x, h in ((160, 150), (330, 90), (560, 120), (1560, 110), (1740, 170))]
    return im
def caverna(im, t=0.0, luz=0.0, x=430, y=470):
    im[:] = _cav()
    if luz > 0: q = luz * (.9 + .1 * math.sin(t * 11)); layer(im, .30 * q, lambda v: (circ(v, (x, y), 420, (255, 140, 60)), circ(v, (x, y), 230, (255, 180, 90))))
def praia(im, t=0.0, k=3): _E.praiz(im, t, k, 760)
# ---------- gente ----------
def _maos(im, P_, sk, s): pline(im, P_, sk, 19 * s); circ(im, P_[0], 9.5 * s, sk); circ(im, P_[1], 9.5 * s, sk); circ(im, P_[-1], 13 * s, sk)
def cabp(im, x, y, s, d=1, t=0.0, mood='neutro', bl=None):
    """cabeça do pajé: velho, cabelo grisalho, faixa de penas curtas, urucum"""
    f = lambda a, b: (x + d * a * s, y + b * s); G_ = (196, 196, 204); sk = PELEP
    for k, a in enumerate(range(-66, 67, 22)): L = 66 if k % 2 else 82; r = math.radians(a - 90); n = (math.cos(r), math.sin(r)); c = (URU, YELLOW, (44, 122, 200))[k % 3]; b = (x + 34 * s * n[0], y - 8 * s + 34 * s * n[1]); e = (x + (34 + L * .72) * s * n[0], y - 8 * s + (34 + L * .72) * s * n[1]); g = (-n[1], n[0]); m = lp2(b, e, .55); poly(im, [b, (m[0] + 11 * s * g[0], m[1] + 11 * s * g[1]), e, (m[0] - 11 * s * g[0], m[1] - 11 * s * g[1])], c); line(im, b, lp2(b, e, .85), mix(c, INK, .35), 2.5 * s)
    poly(im, [f(-44, -20), f(-54, 46), f(-30, 66), f(26, 60), f(46, 36), f(42, -20)], G_); ell(im, (x, y), 38 * s, 46 * s, sk); poly(im, [f(-40, 6), f(-42, -22), f(-24, -42), f(0, -48), f(26, -42), f(41, -20), f(39, 0), f(28, -20), f(0, -27), f(-26, -18)], G_)
    pline(im, [f(41 * math.cos(a), -12 + 36 * math.sin(a) * .7) for a in np.linspace(math.pi * 1.03, math.pi * 1.97, 14)], (236, 220, 184), 11 * s); [circ(im, f(41 * math.cos(a), -12 + 25 * math.sin(a)), 3.6 * s, URU) for a in np.linspace(math.pi * 1.1, math.pi * 1.9, 7)]
    line(im, f(-24, 9), f(34, 9), URU, 9 * s); [line(im, f(a, 19), f(a + 3, 31), URU, 4 * s) for a in (-18, -9, 21, 30)]
    if bl is None: bl = 0 if t % 3.6 < .12 else 1
    for a in (-9, 21):
        q = f(a, 1)
        if mood == 'dorme' or bl == 0: arc(im, q, 9 * s, 6 * s, 10, 170, INK, 4 * s)
        else: z = 1.35 if mood == 'medo' else 1; ell(im, q, 9.5 * s * z, 7.5 * s * z, WHITE); circ(im, (q[0] + d * 1.5 * s, q[1]), 4.6 * s, INK)
        v = 5 if mood in ('medo', 'triste') else -1; line(im, f(a - 9, -13 - (v if a > 0 else 0)), f(a + 9, -13 - (0 if a > 0 else v)), (226, 226, 230), 4.5 * s)
    line(im, f(8, 4), f(12, 17), mix(sk, INK, .35), 4 * s); m = f(8, 30); dk = (88, 28, 28)
    if mood == 'fala': ell(im, m, 11 * s, (3 + 7 * abs(math.sin(t * 7))) * s, dk)
    elif mood == 'medo': ell(im, m, 9 * s, 11 * s, dk)
    elif mood == 'triste': arc(im, (m[0], m[1] + 6 * s), 13 * s, 8 * s, 200, 340, dk, 4.5 * s)
    else: line(im, f(-2, 30), f(18, 30), dk, 4.5 * s)
def maracaz(im, x, y, s=1.0, t=0.0, v=1.0, a=16): _E.maraca(im, x + 5 * s * math.sin(t * 19) * v, y, s, a + 13 * math.sin(t * 19) * v); [arc(im, (x, y - 34 * s), (66 + 24 * j) * s, (66 + 24 * j) * s, d - 26, d + 26, YELLOW, 6 * s) for j in range(2) for d in (180, 0) if v > .5 and math.sin(t * 9.5 + j) > -.2]
def piaga(im, x, y, s=1.0, act='conta', d=1, t=0.0, mood='neutro', chac=1.0):
    """o pajé, pés em y, cerca de 340*s de altura. act: chama (maracá no alto) | conta | medo | triste | escuta | aponta"""
    z = math.sin(t * 2.4); tr = 3 * math.sin(t * 34) if act == 'medo' else 0; x += tr * s; f = lambda a, b: (x + d * a * s, y + b * s); sk = PELEP
    [(line(im, f(e * 20, -110), f(e * 24, -12), sk, 24 * s), ell(im, f(e * 24 + 8, -7), 24 * s, 11 * s, sk), line(im, f(e * 22 - 11, -62), f(e * 22 + 11, -62), URU, 6 * s)) for e in (-1, 1)]
    poly(im, [f(-40, -250), f(40, -250), f(36, -136), f(-36, -136)], sk); [circ(im, f(e * 34, -240), 17 * s, sk) for e in (-1, 1)]
    [line(im, f(a, -160), f(a * 1.35 + 3 * z, -76 - 5 * (k % 2)), (PLH, mix(PLH, INK, .22), mix(PLH, WHITE, .25))[k % 3], 9 * s) for k, a in enumerate(range(-40, 41, 8))]; line(im, f(-42, -160), f(42, -160), URU, 13 * s)
    [line(im, f(-24, -190 + 13 * k), f(24, -190 + 13 * k), mix(sk, INK, .30), 3.5 * s) for k in range(2)]; [line(im, f(e * 12, -226), f(e * 27, -200), URU, 6 * s) for e in (-1, 1)]
    line(im, f(0, -272), f(0, -244), mix(sk, INK, .16), 27 * s); [(pline(im, [(x + w_ * s * math.cos(a), y - 254 * s + h_ * s * math.sin(a)) for a in np.linspace(.1, math.pi - .1, 14)], (90, 54, 38), 3 * s), [circ(im, (x + w_ * s * math.cos(a), y - 254 * s + h_ * s * math.sin(a)), 5.4 * s, c) for a in np.linspace(.15, math.pi - .15, 9)]) for w_, h_, c in ((27, 28, (240, 226, 196)), (36, 50, URU))]
    A = {'chama': (f(34, -240), f(84, -278), f(96, -356 + 6 * z)), 'medo': (f(34, -240), f(72, -272), f(46, -326)), 'triste': (f(34, -240), f(50, -186), f(38, -140)), 'escuta': (f(34, -240), f(74, -270), f(48, -304)), 'aponta': (f(34, -240), f(92, -262), f(150, -290 + 4 * z)), 'conta': (f(34, -240), f(80, -206), f(116, -250 + 9 * z))}[act]
    B = {'chama': (f(-34, -240), f(-84, -222), f(-118, -262 - 8 * z)), 'medo': (f(-34, -240), f(-72, -272), f(-46, -326)), 'conta': (f(-34, -240), f(-70, -196), f(-46, -150))}.get(act, (f(-34, -240), f(-56, -186), f(-46, -134)))
    _maos(im, B, sk, s); cabp(im, x + d * 3 * s, y - 304 * s, s, d, t, mood)
    if act == 'chama': maracaz(im, A[-1][0], A[-1][1] - 34 * s, .82 * s, t, chac, 10 * d)
    elif act in ('conta', 'triste'): _E.maraca(im, B[-1][0], B[-1][1] - 26 * s, .62 * s, -18 * d)
    _maos(im, A, sk, s)
def redep(im, x, y, s=1.0, t=0.0, mood='dorme'):
    """o pajé na rede; mood dorme | medo"""
    b = 7 * math.sin(t * 1.3) * s; X = lambda a: x + a * s + b; c = (196, 84, 60); [line(im, (X(e * 300), y - 120 * s), (x + e * 420 * s, y - 260 * s), (214, 190, 150), 7 * s) for e in (-1, 1)]
    ell(im, (X(-10), y - 34 * s), 190 * s, 40 * s, PELEP); cabp(im, X(-190), y - 84 * s, .95 * s, 1, t, mood, None); poly(im, [(X(-300), y - 120 * s)] + [(X(300 * q), y - 120 * s + 150 * s * (1 - q * q)) for q in np.linspace(-1, 1, 24)] + [(X(300), y - 120 * s)] + [(X(300 * q), y - 120 * s + 78 * s * (1 - q * q)) for q in np.linspace(1, -1, 24)], c); [pline(im, [(X(300 * q), y - 120 * s + h * s * (1 - q * q)) for q in np.linspace(-.97, .97, 20)], (240, 206, 130), 5 * s) for h in (96, 114, 132)]
def costas(im, x, y, s=1.0, i=0, t=0.0):
    """guerreiro sentado, visto de costas"""
    k = ((168, 104, 66), (150, 90, 58), (184, 118, 78))[i % 3]; y += 2 * math.sin(t * 2 + i); rrect(im, x - 60 * s, y - 150 * s, x + 60 * s, y + 90 * s, 46 * s, mix(k, INK, .18)); line(im, (x, y - 130 * s), (x, y + 60 * s), mix(k, INK, .34), 5 * s); [line(im, (x + e * 20 * s, y - 112 * s), (x + e * 46 * s, y - 88 * s), URU, 7 * s) for e in (-1, 1)]; line(im, (x, y - 176 * s), (x, y - 140 * s), mix(k, INK, .3), 26 * s); circ(im, (x, y - 206 * s), 42 * s, (26, 20, 24)); rrect(im, x - 41 * s, y - 214 * s, x + 41 * s, y - 158 * s, 14 * s, (26, 20, 24)); pline(im, [(x + 42 * s * math.cos(a), y - 212 * s + 13 * s * math.sin(a)) for a in np.linspace(.05, math.pi - .05, 12)], (236, 220, 184), 9 * s); [poly(im, xf([(-8, -34), (0, -92), (8, -34)], x, y - 212 * s, s, a), c) for a, c in ((-16, URU), (0, YELLOW), (16, (44, 122, 200)))[i % 2:]]
def roda_c(im, y, xs, s=1.0, t=0.0): [costas(im, x, y + 16 * (k % 2), s, k, t) for k, x in enumerate(xs)]
def guer(im, x, y, s=1.0, t=0.0, i=0, d=1, act='parado', arma=True):
    """guerreiro de frente, com lança"""
    if arma: line(im, (x + d * 44 * s, y - 280 * s), (x + d * 40 * s, y), (120, 78, 46), 8 * s); poly(im, [(x + d * 44 * s - 12 * s, y - 276 * s), (x + d * 44 * s + 12 * s, y - 276 * s), (x + d * 44 * s, y - 322 * s)], (222, 214, 196)); circ(im, (x + d * 44 * s, y - 268 * s), 9 * s, URU)
    _E.tupz(im, x, y, s, t, act, i, d)
# ---------- terror ----------
def fantas(im, x, y, s=1.0, t=0.0, q=1.0, fala=0):
    """fantasma de fumaça, enorme; q = quanto já surgiu"""
    if q < .03: return
    c = (150, 220, 214)
    def f(v):
        for j in range(4, -1, -1):
            pts = []
            for a in np.linspace(math.pi, 2 * math.pi, 22): pts.append((x + (190 + 26 * j) * s * math.cos(a) * (1 + .03 * math.sin(t * 3 + a * 4 + j)), y - 330 * s * q + (190 + 24 * j) * s * math.sin(a)))
            for k in range(13): z = 1 - k / 6; pts.append((x + (190 + 26 * j) * s * z, y + (70 * math.sin(k * 1.57 + t * 2 + j) - 20) * s))
            layer(v, .20 + .13 * (4 - j) / 4, lambda n, pts=pts, j=j: poly(n, pts, mix(c, (40, 60, 120), .16 * j)))
        [layer(v, .55, lambda n, e=e: pline(n, [(x + e * (170 + 20 * k) * s, y + (-210 - 26 * k * math.sin(t * 1.6 + k * .5) + 10 * k) * s) for k in range(9)], mix(c, WHITE, .2), 46 * s)) for e in (-1, 1)]
        h = y - 330 * s * q; [(ell(v, (x + e * 66 * s, h - 10 * s), 40 * s, 52 * s, (12, 16, 44), e * 14), circ(v, (x + e * 66 * s, h - 4 * s), (15 + 3 * math.sin(t * 5)) * s, (255, 210, 90))) for e in (-1, 1)]; ell(v, (x, h + 96 * s), 42 * s, (34 + (22 * abs(math.sin(t * 6)) if fala else 8 * math.sin(t * 2))) * s, (12, 16, 44))
    layer(im, min(1, q * 1.4), f)
def tocha(im, x, y, s=1.0, t=0.0, on=0.0):
    line(im, (x, y), (x, y - 210 * s), (112, 70, 44), 22 * s); ell(im, (x, y - 214 * s), 28 * s, 34 * s, (184, 110, 48)); [line(im, (x - 24 * s, y - (196 - 14 * k) * s), (x + 24 * s, y - (204 - 14 * k) * s), (228, 180, 110), 5 * s) for k in range(3)]; ell(im, (x, y), 64 * s, 16 * s, (88, 70, 84))
    if on > .03: layer(im, .3 * on, lambda v: circ(v, (x, y - 290 * s), 150 * s, (255, 170, 70))); _E.fire(im, x, y - 214 * s, 1.35 * s * on, t)
    else: _E.smoke(im, x, y - 250 * s, .5 * s, t, (130, 130, 150), 4, 16)
def cranio(im, x, y, s=1.0):
    c = (236, 228, 208); circ(im, (x, y - 70 * s), 76 * s, c); rrect(im, x - 46 * s, y - 40 * s, x + 46 * s, y + 20 * s, 14 * s, c); layer(im, .18, lambda v: circ(v, (x + 24 * s, y - 56 * s), 56 * s, INK)); circ(im, (x - 8 * s, y - 76 * s), 62 * s, c); [ell(im, (x + e * 30 * s, y - 56 * s), 20 * s, 23 * s, (40, 26, 44)) for e in (-1, 1)]; poly(im, [(x, y - 34 * s), (x + 11 * s, y - 12 * s), (x - 11 * s, y - 12 * s)], (40, 26, 44)); [line(im, (x + a * s, y - 2 * s), (x + a * s, y + 18 * s), (120, 104, 96), 4 * s) for a in (-28, -14, 0, 14, 28)]
def cobrae(im, x, y, s=1.0, t=0.0):
    """cobra enroscada, com a cabeça erguida"""
    c = (70, 150, 84); c2 = mix(c, INK, .35)
    for k in range(3): w = (150 - 34 * k) * s; yy = y - 34 * k * s; ell(im, (x, yy), w, 38 * s, c2); ell(im, (x, yy - 7 * s), w, 34 * s, c); [ell(im, (x + w * .86 * math.cos(a), yy - 5 * s + 26 * s * math.sin(a)), 14 * s, 8 * s, (226, 196, 84)) for a in np.linspace(.35, 2.8, 5)]
    N_ = [(x + 26 * s * math.sin(k * .55 + t * 2) * k / 7, y - (74 + 17 * k) * s) for k in range(8)]; pline(im, N_, c2, 40 * s); pline(im, N_, c, 32 * s); h = N_[-1]; ell(im, (h[0] + 14 * s, h[1] - 10 * s), 42 * s, 28 * s, c); [circ(im, (h[0] + (14 + e * 14) * s, h[1] - 20 * s), 8 * s, YELLOW) for e in (-1, 1)]; [ell(im, (h[0] + (14 + e * 14) * s, h[1] - 20 * s), 2.8 * s, 7 * s, INK) for e in (-1, 1)]
    if math.sin(t * 4) > .1: line(im, (h[0] + 22 * s, h[1] + 14 * s), (h[0] + 26 * s, h[1] + 36 * s), RED, 5 * s); [line(im, (h[0] + 26 * s, h[1] + 36 * s), (h[0] + (26 + e * 10) * s, h[1] + 50 * s), RED, 4 * s) for e in (-1, 1)]
# ---------- sinais ----------
def solneg(im, x, y, r, t=0.0, q=1.0):
    """sol sendo coberto por uma mancha escura"""
    sun(im, x, y, r, t); layer(im, .9, lambda v: [circ(v, (x + (1 - q) * 3 * r + a * r, y + b * r + 6 * math.sin(t + a * 5)), z * r, (22, 18, 40)) for a, b, z in ((0, 0, .98), (-.55, .3, .6), (.6, -.2, .7), (.3, .6, .55), (-.4, -.55, .6), (1.1, .25, .5))]) if q > 0 else None; circ(im, (x, y), r * 1.05, (255, 176, 70), 5) if q > .9 else None
def corujag(im, x, y, s=1.0, t=0.0, canta=1): line(im, (x - 190 * s, y + 84 * s), (x + 190 * s, y + 74 * s), (96, 62, 44), 22 * s); [ell(im, (x + a * s, y + (76 + b) * s), 34 * s, 14 * s, (70, 150, 84), z) for a, b, z in ((-170, -22, -30), (160, -20, 24), (186, 14, -10))]; _E.coruja(im, x, y, s, t); [arc(im, (x, y - 20 * s), (104 + 34 * j) * s, (104 + 34 * j) * s, d - 24, d + 24, CYAN, 8 * s) for j in range(3) for d in (0, 180) if canta and (t * 2.4) % 3 > j]
def arvv(im, x, y, h, bend=0.0, s=1.0, c=(44, 122, 84), t=0.0):
    """árvore que se dobra (bend -1..1)"""
    N_ = [(x + bend * h * .62 * q ** 2, y - h * q * (1 - .22 * abs(bend) * q)) for q in np.linspace(0, 1, 12)]; [line(im, N_[k], N_[k + 1], (88, 58, 42), (30 - 1.6 * k) * s) for k in range(11)]; e = N_[-1]; [circ(im, (e[0] + a * s + bend * 26 * s, e[1] + b * s), r * s, mix(c, (130, 190, 90), k * .07)) for k, (a, b, r) in enumerate(((-56, 24, 54), (54, 26, 56), (0, -26, 66), (-26, 4, 44), (34, -10, 40)))]
    if abs(bend) > .3: [layer(im, .8, lambda v, k=k: ell(v, (e[0] + bend * (60 + 70 * ((t * .7 + k * .3) % 1)) * s, e[1] + (40 + 130 * ((t * .7 + k * .3) % 1)) * s), 11 * s, 5 * s, c, 40 * k + 60 * t)) for k in range(4)]
def luas(im, x, y, r, t=0.0, q=1.0): c = mix((244, 238, 214), (196, 30, 34), q); layer(im, .25, lambda v: circ(v, (x, y), r * (1.3 + .04 * math.sin(t * 2)), c)); circ(im, (x, y), r, c); [circ(im, (x + a * r, y + b * r), z * r, mix(c, INK, .14)) for a, b, z in ((-.4, -.3, .2), (.35, .2, .26), (.05, .55, .13), (.4, -.5, .12), (-.5, .35, .12))]; [layer(im, .75, lambda v, k=k: ell(v, (x + (-.7 + .5 * k) * r * 1.2, y + (.1 + .28 * (k % 2)) * r), r * .62, r * .09, mix((120, 16, 30), (180, 180, 200), 1 - q))) for k in range(4)]
# ---------- navio ----------
def garca(im, x, y, s=1.0, t=0.0, d=1):
    z = math.sin(t * 6); f = lambda a, b: (x + d * a * s, y + b * s); poly(im, [f(-10, 0), f(-60, -54 - 30 * z), f(-96, -30 - 48 * z), f(-46, 4)], WHITE); poly(im, [f(6, 0), f(34, -58 - 32 * z), f(80, -44 - 48 * z), f(34, 6)], (226, 232, 240)); ell(im, f(0, 4), 44 * s, 15 * s, WHITE); pline(im, [f(36, 0), f(56, -12), f(70, -6)], WHITE, 9 * s); line(im, f(72, -6), f(100, 0), ORANGE, 6 * s); line(im, f(-40, 6), f(-84, 14), (60, 60, 70), 5 * s)
def naum(im, x, y, s=1.0, t=0.0, q=0.0, hl=None, onda=True, velas=1.0):
    """navio português visto como monstro (q=0: casco negro com olhos, troncos sem folhas) ou como navio (q=1: madeira, cruz na vela). hl: mastros|cordas|velas|casco destaca; velas = quanto as asas se abrem"""
    y += 10 * s * math.sin(t * 1.4); rl = 1.6 * math.sin(t * 1.1); f = lambda a, b: xf([(a, b)], x, y, s, rl)[0]; ny_ = (24, 20, 30); cas = mix(ny_, (128, 80, 50), q); tr = mix((62, 48, 50), (110, 74, 48), q); vl = mix((226, 230, 240), (246, 236, 214), q)
    H_ = lambda n, c: YELLOW if hl == n else c
    ms = ((-190, 330, 150), (0, 430, 190), (190, 340, 150))
    for a, h, w in ms:
        line(im, f(a, 0), f(a, -h), H_('mastros', tr), 24 * s)
        if q < .95: [line(im, f(a, -h * z), f(a + e * L, -h * z - L * .62), H_('mastros', tr), 9 * s * (1 - q) + 1) for z, e, L in ((.55, -1, 60), (.68, 1, 66), (.8, -1, 50), (.9, 1, 40), (.98, -1, 24))]
        line(im, f(a - w * .56, -h * .84), f(a + w * .56, -h * .84), H_('mastros', tr), 11 * s)
    for a, h, w in ms:
        for e in (-1, 1): pline(im, [f(a + e * 8, -h * .95), f(a + e * w * .30, -h * .45 + 26 * (1 - q)), f(a + e * w * .55, -30)], H_('cordas', mix((74, 120, 62), (206, 178, 130), q)), (8 if hl == 'cordas' else 5) * s)
        if hl == 'cordas' or q < .5: [ell(im, f(a + e * w * (.14 + .12 * k), -h * (.78 - .17 * k)), 11 * s, 6 * s, (96, 164, 80), 40 * e) for e in (-1, 1) for k in range(3)] if q < .5 else None
    if velas > .03:
        for a, h, w in ms:
            b = 26 * velas + 6 * math.sin(t * 2 + a); W2 = w * .56 * (.35 + .65 * velas); top, bot = -h * .83, -h * .83 + h * .58 * velas
            poly(im, [f(a - W2, top), f(a + W2, top)] + [f(a + W2 + b * math.sin(math.pi * z), lerp(top, bot, z)) for z in np.linspace(.1, 1, 8)] + [f(a - W2 + b * math.sin(math.pi * z), lerp(top, bot, z)) for z in np.linspace(1, .1, 8)], H_('velas', vl))
            [pline(im, [f(a + W2 * z + b * math.sin(math.pi * v), lerp(top, bot, v)) for v in np.linspace(.05, .95, 7)], mix(vl, INK, .16), 3 * s) for z in (-.5, 0, .5)]
            if q > .3 and velas > .8: c_ = f(a + b * .9, (top + bot) / 2); layer(im, q, lambda v, c_=c_, w=w: (rrect(v, c_[0] - 9 * s, c_[1] - w * .22 * s, c_[0] + 9 * s, c_[1] + w * .22 * s, 2, (206, 44, 48)), rrect(v, c_[0] - w * .2 * s, c_[1] - 9 * s, c_[0] + w * .2 * s, c_[1] + 9 * s, 2, (206, 44, 48))))
    hull = [f(-330, -86), f(-262, -60), f(250, -60), f(300, -100), f(372, -112), f(318, 20), f(250, 84), f(-228, 84), f(-300, 10)]; poly(im, hull, H_('casco', cas)); [pline(im, [f(-290, -34 + 30 * k), f(300 - 12 * k, -34 + 30 * k)], mix(H_('casco', cas), INK if q > .3 or hl == 'casco' else (90, 84, 110), .3), 5 * s) for k in range(3)]
    if q < .95:
        def ol(v): [(poly(v, [f(210 + e * 58 - 34, -34 + 10 * e), f(210 + e * 58 + 30, -52 + 10 * e), f(210 + e * 58 + 14, -14 + 6 * e)], (255, 80, 50)), circ(v, f(212 + e * 58, -32 + 8 * e), 7 * s, INK)) for e in (-1, 1)]; [poly(v, [f(150 + 34 * k, 22), f(180 + 34 * k, 20), f(166 + 34 * k, 54)], WHITE) for k in range(4)]
        layer(im, 1 - q, ol)
    else: [rrect(im, f(a, -14)[0] - 13 * s, f(a, -14)[1] - 11 * s, f(a, -14)[0] + 13 * s, f(a, -14)[1] + 13 * s, 3, (60, 36, 26)) for a in range(-210, 260, 78)]
    if onda: [poly(im, [(x + a * s, y + (62 + 20 * j) * s + 12 * s * math.sin(a / 46 + t * 3 + j * 2) + (abs(a) / 440) ** 4 * 34 * s) for a in range(-440, 450, 16)] + [(x + a * s, y + (100 + 16 * j + 34 * math.sqrt(max(0, 1 - (a / 440) ** 2))) * s) for a in range(440, -450, -16)], c) for j, c in enumerate(((206, 236, 242), (40, 112, 146)))]
def algema(im, x, y, s=1.0, t=0.0, q=1.0):
    c = (150, 158, 176); d = 170 * s; [(circ(im, (x + e * d, y), 84 * s, mix(c, INK, .4), 34 * s), circ(im, (x + e * d, y), 84 * s, c, 24 * s), rrect(im, x + e * d - 22 * s, y - 112 * s, x + e * d + 22 * s, y - 70 * s, 6 * s, mix(c, INK, .3))) for e in (-1, 1)]; [ell(im, (x + a * s, y + (18 * math.sin(math.pi * (a + 84) / 168) + 3 * math.sin(t * 3)) * s), 21 * s, 12 * s, mix(c, INK, .15 + .2 * (k % 2))) for k, a in enumerate(range(-76, 80, 26))]
def silabas(im, sil, fortes, x, y, u, at, passo=.34, sz=84, w=150, bate=None, mudas=0):
    """sílabas em cartões; as fortes são mais altas; bate = índice aceso; mudas = quantas no fim não contam"""
    n = len(sil); x0 = x - (n - 1) * w / 2
    for k, s in enumerate(sil):
        q = P(u, at + passo * k, .3)
        if q <= .02: continue
        F = k + 1 in fortes; m = k >= n - mudas; on = bate == k; h = (118 if F else 78) * (1.12 if on else 1); c = GREY if m else (ORANGE if F else (76, 110, 170)); xx = x0 + k * w
        layer(im, q * (.5 if m else 1), lambda v: (rrect(v, xx - w * .45, y - h, xx + w * .45, y + 74, 18, mix(c, WHITE, .3 if on else 0)), T(v, s, xx, y - 6, sz, INK if F or m else WHITE, 'anton', maxw=int(w * .8)))); T(im, '–' if m else str(k + 1), xx, y + 112, 44, c if not m else GREY, 'bold', q)
