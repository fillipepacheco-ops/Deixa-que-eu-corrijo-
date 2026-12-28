# Desenhos de "Amazônia sem garimpo" (PAS 2): fundo do rio (agua), margem do rio com a mata (margem), gota de mercúrio com rosto (gotah), algas, bichinho (zoo), lambari, tucunaré (tucu), traíra, pacu, bactéria (bact), metilmercúrio (mehg), canoa, mochila que enche, folha com peixe (folhap),
# prancheta de animação (tela), sucessão da mata (sucess), depósito (estante), mapa (tiy), mãos, joia, prova (papelp).
# Uso: from base import *; from rio_vivo import *. Servem para O último tamoio, Matança, Lei 10.639, Dos canibais e textos de ecologia, água e povos indígenas.
from base import *
import engine as _E
HGC = _E.HGC; FOLHA = (74, 150, 74); BARRO = (150, 98, 58); PLACA = (6, 26, 34)
def placa(im, s, x, y, size, c, u, at, maxw=1500):
    """título com placa escura, para ler sobre qualquer cenário"""
    q = P(u, at)
    if q <= .02: return
    sp = txt(s, 'anton', size, c); k = min(1, (maxw - 60) / sp.shape[1]); w = sp.shape[1] * k + 64; layer(im, q * .86, lambda v: rrect(v, x - w / 2, y - size * .68, x + w / 2, y + size * .68, 22, PLACA)); pop(im, s, x, y, size, c, u, at, maxw=maxw - 60)
def risca(im, x0, x1, y, q, c=RED, th=13): line(im, (x0, y + 8), (lerp(x0, x1, q), lerp(y + 8, y - 8, q)), c, th) if q > .02 else None
# ---------- cenários ----------
@lru_cache(4)
def _agua(k):
    a, b = (((40, 140, 156), (8, 46, 72)), ((150, 110, 62), (62, 40, 28)), ((22, 74, 100), (6, 18, 40)))[k]; im = np.array(grad(a, b)); r = np.random.RandomState(5 + k); lama = (((92, 76, 58), (92, 62, 40), (52, 44, 48)))[k]
    for j in range(16): x = r.uniform(0, W); h = r.uniform(120, 330); [pline(im, [(x + 26 * e + 18 * math.sin(z * 3 + j), 840 - h * z) for z in np.linspace(0, 1, 9)], mix(b, (40, 130, 100), .45), 13) for e in (-1, 0, 1)]
    im[:] = cv2.GaussianBlur(im, (0, 0), 5); poly(im, [(-10, H + 10), (-10, 800)] + [(x, 800 + 26 * math.sin(x / 210) + 12 * math.sin(x / 70)) for x in range(0, W + 40, 30)] + [(W + 40, H + 10)], lama)
    for _ in range(170): p = (r.uniform(0, W), r.uniform(835, H)); ell(im, p, r.uniform(5, 26), r.uniform(3, 9), mix(lama, INK if r.rand() < .5 else (214, 180, 130), r.uniform(.1, .35)))
    for x, s in ((90, 1.3), (380, .8), (1500, .9), (1810, 1.4)): ell(im, (x, 822), 90 * s, 46 * s, mix(lama, (96, 110, 120), .6)); ell(im, (x - 20 * s, 806), 50 * s, 18 * s, mix(lama, (170, 180, 186), .5))
    return im
def agua(im, t=0.0, k=0, bol=True):
    im[:] = _agua(k); layer(im, .10, lambda v: [poly(v, [(120 + 400 * j + 34 * math.sin(t * .5 + j), 0), (250 + 400 * j + 34 * math.sin(t * .5 + j), 0), (470 + 400 * j, 830), (180 + 400 * j, 830)], WHITE) for j in range(5)])
    if bol: [circ(im, ((97 * j + 31) % W + 10 * math.sin(t + j), (900 - (t * (26 + 5 * (j % 4)) + 137 * j)) % 820), 4 + j % 5, mix(_agua(k)[300, 5].tolist(), WHITE, .35)) for j in range(16)]
@lru_cache(6)
def _margem(k, sujo=0):
    a, b = (((104, 176, 206), (236, 232, 196)), ((56, 44, 96), (248, 158, 92)), ((10, 18, 48), (40, 74, 100)))[k]; im = np.array(grad(a, b, H)); r = np.random.RandomState(11); esc = (0, .22, .55)[k]
    circ(im, (1500, 190), 74, ((255, 246, 200), (255, 214, 130), (240, 240, 224))[k])
    for y, c, h, s, n in ((560, (86, 150, 120), 190, .5, 22), (600, (48, 118, 84), 260, .72, 15), (636, (24, 86, 60), 320, .95, 10)):
        c = mix(c, (20, 20, 50), esc); [_E.gigante(im, W * (j + .5 + r.uniform(-.3, .3)) / n, y, h * r.uniform(.75, 1.15), s, mix(c, (110, 170, 80), r.uniform(0, .22)), mix(c, INK, .4)) for j in range(n)]; rrect(im, 0, y - 14, W, 660, 0, mix(c, INK, .12))
    R_ = mix(((56, 138, 160), (150, 100, 60))[sujo], (14, 24, 56), esc); g = np.linspace(0, 1, H - 650)[:, None, None]; im[650:] = np.repeat((np.array(mix(R_, WHITE, .16)) * (1 - g) + np.array(mix(R_, INK, .35)) * g).astype(np.uint8), W, 1); rrect(im, 0, 646, W, 660, 0, mix((150, 120, 80), (14, 24, 56), esc))
    for j in range(60): x, y = r.uniform(0, W), 676 + 390 * r.rand() ** 1.3; line(im, (x, y), (x + r.uniform(40, 150), y), mix(R_, WHITE, r.uniform(.1, .3)), 3)
    return im
def margem(im, t=0.0, k=0, sujo=0.0):
    im[:] = _margem(k) if sujo < .02 else _margem(k, 1) if sujo > .98 else cv2.addWeighted(_margem(k), 1 - sujo, _margem(k, 1), sujo, 0)
    [line(im, ((211 * j + 40 * t) % (W + 200) - 100, 700 + 46 * (j % 8)), ((211 * j + 40 * t) % (W + 200) - 20, 700 + 46 * (j % 8)), WHITE if j % 3 == 0 else (150, 210, 220), 3) for j in range(10)]
    if k < 2: [_E.ave(im, (t * 60 + 460 * j) % (W + 200) - 100, 150 + 50 * (j % 3), .6, t + j, (40, 60, 70)) for j in range(4)]
    else: [circ(im, ((197 * j) % W + 30 * math.sin(t * .8 + j), 420 + (83 * j) % 220 + 14 * math.sin(t + 2 * j)), 4 + 2 * math.sin(t * 3 + j), (230, 240, 130)) for j in range(16)]
# ---------- mercúrio ----------
def gotah(im, x, y, s=1.0, t=0.0, mood='esperta', dx=0.0):
    """a gota de mercúrio, com rosto"""
    y += 6 * s * math.sin(t * 2.3); f = lambda a, b: (x + a * s, y + b * s); p = [f(0, -150)] + [f(84 * math.cos(a), 10 + 84 * math.sin(a)) for a in np.linspace(-.62, math.pi + .62, 26)]
    poly(im, [(a + 7 * s, b + 9 * s) for a, b in p], mix(HGC, INK, .62)); poly(im, p, HGC); poly(im, [f(0, -150), f(68, -39)] + [f(84 * math.cos(a), 10 + 84 * math.sin(a)) for a in np.linspace(-.62, 1.5, 14)] + [f(34, 30)], mix(HGC, (84, 100, 130), .38)); ell(im, f(-36, -26), 15 * s, 30 * s, WHITE, 24); circ(im, f(-46, 26), 8 * s, WHITE)
    bl = t % 3.3 < .12
    for e in (-1, 1):
        q = f(e * 27 + 6 * dx, 12)
        if bl: line(im, (q[0] - 13 * s, q[1]), (q[0] + 13 * s, q[1]), INK, 6 * s)
        else: ell(im, q, 15 * s, 18 * s, WHITE); circ(im, (q[0] + 6 * dx * s, q[1] + 2 * s), 9 * s, INK); (line(im, (q[0] - e * 18 * s, q[1] - 17 * s), (q[0] + e * 17 * s, q[1] - 27 * s), INK, 7 * s) if mood == 'esperta' else None)
    arc(im, f(6 * dx + 4, 40), 22 * s, 13 * s, 10, 165, INK, 6 * s)
def pts(im, x, y, rx, ry, n, r=6, sd=3, t=0.0):
    """pontinhos de mercúrio espalhados numa elipse"""
    g = np.random.RandomState(sd)
    for _ in range(int(n)): a, d = g.uniform(0, 6.28), math.sqrt(g.rand()); q = (x + rx * d * math.cos(a), y + ry * d * math.sin(a)); circ(im, q, r + 2, (50, 60, 84)); circ(im, q, r, (226, 234, 246)); circ(im, (q[0] - r * .3, q[1] - r * .3), max(1, r * .35), WHITE)
def bact(im, x, y, s=1.0, t=0.0, c=(150, 200, 90), a=0, rosto=True):
    f = lambda q: xf([q], x, y, s, a + 5 * math.sin(t * 3 + x))[0]; [pline(im, [f((-78 - 16 * k, 18 * j + 10 * math.sin(t * 9 + k * 1.3 + j))) for k in range(6)], mix(c, INK, .3), 5 * s) for j in (-1, 0, 1)]
    a_, b_ = f((-50, 0)), f((50, 0)); line(im, a_, b_, mix(c, INK, .4), 92 * s); [circ(im, q, 46 * s, mix(c, INK, .4)) for q in (a_, b_)]; line(im, a_, b_, c, 78 * s); [circ(im, q, 39 * s, c) for q in (a_, b_)]; [circ(im, f(q), 7 * s, mix(c, WHITE, .4)) for q in ((-40, -14), (-14, 16), (-60, 12), (8, -20))]
    if rosto: [(circ(im, f((44 + e * 17, -4)), 11 * s, WHITE), circ(im, f((46 + e * 17, -3)), 6 * s, INK)) for e in (-1, 1)]; pline(im, [f((34, 17)), f((46, 24)), f((58, 17))], INK, 5 * s)
def atomo(im, x, y, r, c, s_=''): circ(im, (x + r * .08, y + r * .1), r, mix(c, INK, .5)); circ(im, (x, y), r, c); ell(im, (x - r * .35, y - r * .4), r * .28, r * .18, WHITE, -30); T(im, s_, x, y, int(r * .85), INK, 'bold') if s_ else None
def mehg(im, x, y, s=1.0, t=0.0, q=1.0):
    """metilmercúrio: carbono com três hidrogênios, preso ao mercúrio"""
    x -= 60 * s; w = 4 * math.sin(t * 2); C_ = (74, 84, 96)
    for a in (120, 180, 240): p = (x + 104 * s * math.cos(math.radians(a + w)), y + 104 * s * math.sin(math.radians(a + w))); line(im, (x, y), p, SILVER, 13 * s); atomo(im, *p, 34 * s * q, (236, 240, 246), 'H')
    line(im, (x, y), (x + 170 * s, y), SILVER, 16 * s); circ(im, (x, y), 56 * s, C_); ell(im, (x - 20 * s, y - 24 * s), 15 * s, 10 * s, WHITE, -30); T(im, 'C', x, y, int(48 * s), WHITE, 'bold'); atomo(im, x + 178 * s, y, 82 * s, HGC, 'Hg')
# ---------- cadeia alimentar ----------
def algas(im, x, y, rx, ry, n=40, t=0.0, sd=1, hg=0):
    g = np.random.RandomState(sd)
    for k in range(n):
        a, d = g.uniform(0, 6.28), math.sqrt(g.rand()); q = (x + rx * d * math.cos(a) + 5 * math.sin(t + k), y + ry * d * math.sin(a) + 5 * math.cos(t * .8 + k)); c = ((110, 206, 96), (150, 220, 110), (70, 176, 120))[k % 3]
        (ell(im, q, 15, 8, c, k * 37), line(im, (q[0] - 8, q[1]), (q[0] + 8, q[1]), mix(c, INK, .3), 2)) if k % 3 else [circ(im, (q[0] + 10 * j, q[1] + 4 * math.sin(j + t)), 7, c) for j in range(4)]
        if k < hg: circ(im, q, 6, (226, 234, 246))
def zoo(im, x, y, s=1.0, t=0.0, d=1, hg=0):
    """bichinho da água (microcrustáceo)"""
    y += 6 * s * math.sin(t * 5); f = lambda a, b: (x + d * a * s, y + b * s); c = (238, 176, 120); [pline(im, [f(50, -20 + 6 * e), f(80, e * (54 + 10 * math.sin(t * 7))), f(30, e * 92)], mix(c, INK, .2), 6 * s) for e in (-1, 1)]; [pline(im, [f(-50, 0), f(-96, e * 14), f(-126, e * 26)], mix(c, INK, .15), 7 * s) for e in (-1, 1)]; [line(im, f(-30 + 22 * k, 26), f(-40 + 22 * k + 8 * math.sin(t * 12 + k), 56), mix(c, INK, .2), 6 * s) for k in range(4)]
    ell(im, f(0, 0), 62 * s, 34 * s, c); [arc(im, f(-34 + 26 * k, 0), 8 * s, 30 * s, -80, 80, mix(c, INK, .2), 4 * s) for k in range(3)]; circ(im, f(44, -4), 12 * s, WHITE); circ(im, f(46, -4), 7 * s, INK); pts(im, x - d * 8 * s, y, 40 * s, 18 * s, hg, 6 * s)
def lamb(im, x, y, s=1.0, t=0.0, d=1, hg=0, c=(204, 216, 224)):
    """peixe pequeno (lambari)"""
    z = 7 * math.sin(t * 8 + x) * s; f = lambda a, b: (x + d * a * s, y + b * s); poly(im, [f(-52, 0), (x - d * 98 * s, y - 32 * s + z), (x - d * 84 * s, y + z), (x - d * 98 * s, y + 32 * s + z)], (240, 130, 70)); poly(im, [f(66, 0)] + [f(66 * math.cos(a), 29 * math.sin(a)) for a in np.linspace(.3, 2 * math.pi - .3, 26)], c); poly(im, [f(-50, -3), f(50, -7), f(50, 1), f(-50, 5)], (120, 150, 170)); poly(im, [f(-14, -26), f(16, -28), f(-10, -48)], (240, 130, 70)); circ(im, f(42, -7), 9 * s, WHITE); circ(im, f(43, -7), 5 * s, INK); pts(im, x - d * 8 * s, y + 2 * s, 38 * s, 16 * s, hg, 6 * s)
def tucu(im, x, y, s=1.0, t=0.0, d=1, hg=0, boca=0.0, rx=False):
    """tucunaré: três faixas e a mancha redonda na cauda"""
    c = (206, 190, 70) if not rx else (60, 92, 116); esc = (60, 70, 44) if not rx else (44, 72, 96); z = 12 * math.sin(t * 5) * s; f = lambda a, b: (x + d * a * s, y + b * s)
    poly(im, [f(-150, -14), (x - d * 236 * s, y - 70 * s + z), (x - d * 214 * s, y + z), (x - d * 236 * s, y + 70 * s + z), f(-150, 16)], mix(c, (236, 110, 60), .45 if not rx else 0)); poly(im, [f(-110, -58), f(-60, -104), f(20, -112), f(70, -70)], mix(c, INK, .25)); poly(im, [f(-90, 58), f(-40, 104), f(0, 66)], mix(c, (236, 90, 60), .6 if not rx else 0))
    b = 24 * boca; poly(im, [f(186, 6 - b), f(150, -44), f(90, -72), f(0, -80), f(-90, -58), f(-160, -18), f(-160, 20), f(-90, 60), f(0, 76), f(90, 66), f(150, 42), f(180, 24 + b), f(140, 10)], c); [poly(im, [f(a - 13, -76 + abs(a) * .14), f(a + 13, -78 + abs(a) * .14), f(a + 7, 26), f(a - 5, 26)], esc) for a in (-74, 2, 72)]
    circ(im, f(-176, 0), 19 * s, (240, 206, 90) if not rx else esc); circ(im, f(-176, 0), 12 * s, INK); circ(im, f(118, -22), 17 * s, (220, 70, 50)); circ(im, f(119, -22), 10 * s, INK); arc(im, f(74, 0), 20 * s, 52 * s, -80, 80, mix(c, INK, .3), 5 * s); poly(im, [f(56, 8), f(0, 34), f(12, -6)], mix(c, (240, 130, 70), .5 if not rx else 0)); pts(im, x - d * 20 * s, y + 2 * s, 104 * s, 44 * s, hg, 8 * s)
def trai(im, x, y, s=1.0, t=0.0, d=1, hg=0):
    """traíra: corpo comprido e dentes"""
    c = (120, 96, 70); z = 9 * math.sin(t * 5) * s; f = lambda a, b: (x + d * a * s, y + b * s); poly(im, [f(-140, 0), (x - d * 208 * s, y - 48 * s + z), (x - d * 208 * s, y + 48 * s + z)], mix(c, INK, .2)); poly(im, [f(-30, -44), f(30, -44), f(10, -88), f(-24, -84)], mix(c, INK, .2)); poly(im, [f(170, 2), f(120, -34), f(40, -46), f(-60, -42), f(-150, -14), f(-150, 16), f(-60, 40), f(40, 44), f(130, 30), f(166, 16), f(120, 6)], c); [ell(im, f(-110 + 40 * k, -14 + 10 * (k % 2)), 17 * s, 10 * s, mix(c, INK, .35)) for k in range(6)]; [poly(im, [f(126 + 12 * k, 5), f(134 + 12 * k, 5), f(130 + 12 * k, 15)], WHITE) for k in range(3)]; circ(im, f(110, -14), 12 * s, YELLOW); circ(im, f(111, -14), 7 * s, INK); pts(im, x - d * 30 * s, y, 90 * s, 24 * s, hg, 8 * s)
def pacu(im, x, y, s=1.0, t=0.0, d=1, hg=0):
    """pacu: redondo, come frutos"""
    c = (112, 128, 142); z = 9 * math.sin(t * 5) * s; f = lambda a, b: (x + d * a * s, y + b * s); poly(im, [f(-96, 0), (x - d * 166 * s, y - 56 * s + z), (x - d * 150 * s, y + z), (x - d * 166 * s, y + 56 * s + z)], mix(c, INK, .2)); poly(im, [f(-50, -70), f(-10, -118), f(24, -84)], mix(c, INK, .2)); poly(im, [f(-60, 60), f(-30, 116), f(10, 80)], (226, 120, 70)); ell(im, f(0, 0), 122 * s, 88 * s, c); ell(im, f(16, 36), 84 * s, 44 * s, mix(c, (240, 170, 110), .55)); circ(im, f(76, -18), 15 * s, WHITE); circ(im, f(77, -18), 9 * s, INK); arc(im, f(104, 10), 14 * s, 9 * s, 90, 200, INK, 5 * s); arc(im, f(44, 0), 16 * s, 48 * s, -80, 80, mix(c, INK, .3), 5 * s); pts(im, x - d * 20 * s, y, 70 * s, 44 * s, hg, 8 * s)
def acai(im, x, y, s=1.0, n=9): [circ(im, (x + ((k % 3) - 1) * 24 * s + 8 * (k // 3 % 2) * s, y + (k // 3) * 22 * s), 14 * s, mix((92, 40, 96), WHITE, .1 * (k % 2))) for k in range(n)]
# ---------- gente e objetos ----------
def canoa(im, x, y, s=1.0, t=0.0, i=0, d=1, rede=False, n=1):
    """canoa com remador (linha da água em y)"""
    y += 5 * s * math.sin(t * 1.6); poly(im, [(x + e_ * s, y + b * s) for e_, b in ((-230, -46), (-190, -20), (190, -20), (230, -46), (196, 26), (-196, 26))], (112, 70, 44)); poly(im, [(x + e_ * s, y + b * s) for e_, b in ((-226, -44), (-190, -20), (190, -20), (226, -44), (190, -8), (-190, -8))], (84, 50, 34))
    for j in range(n):
        X = x + (-60 + 130 * j) * s * d; k = ((168, 104, 66), (150, 90, 58), (184, 118, 78))[(i + j) % 3]; c = ((214, 66, 54), (40, 132, 110), (236, 176, 60))[(i + j) % 3]; rrect(im, X - 38 * s, y - 136 * s, X + 38 * s, y - 14 * s, 20 * s, c); r = 16 * math.sin(t * 1.6 + j); h = (X + d * (58 + r) * s, y - 76 * s)
        line(im, (h[0] - d * 26 * s, y - 170 * s), (h[0] + d * 26 * s, y + 40 * s), BROWN, 9 * s); ell(im, (h[0] + d * 28 * s, y + 46 * s), 13 * s, 30 * s, BROWN, -d * 14); pline(im, [(X + d * 30 * s, y - 116 * s), (X + d * 52 * s, y - 84 * s), h], mix(k, INK, .06), 18 * s); circ(im, h, 11 * s, k)
        ell(im, (X, y - 182 * s), 38 * s, 41 * s, (24, 18, 22)); circ(im, (X + 4 * d * s, y - 177 * s), 32 * s, k); poly(im, [(X + 35 * s * math.cos(a), y - 184 * s + 37 * s * math.sin(a)) for a in np.linspace(math.pi, 2 * math.pi, 14)], (24, 18, 22)); [circ(im, (X + (d * 6 + e * 11) * s, y - 174 * s), 4 * s, INK) for e in (-1, 1)]; arc(im, (X + d * 6 * s, y - 164 * s), 9 * s, 5 * s, 15, 165, mix(k, INK, .55), 4 * s)
def folhap(im, x, y, s=1.0, t=0.0, hg=0, vapor=True):
    """peixe assado servido na folha"""
    p = [(x + 330 * s * math.cos(a), y + 128 * s * math.sin(a) * (1 + .05 * math.sin(9 * a))) for a in np.linspace(0, 6.283, 50)]; poly(im, [(a + 8, b + 12) for a, b in p], (40, 24, 18)); poly(im, p, FOLHA); line(im, (x - 330 * s, y), (x + 330 * s, y), mix(FOLHA, WHITE, .3), 8 * s); [line(im, (x + a * s, y), (x + (a + 44) * s, y + e * 92 * s), mix(FOLHA, WHITE, .16), 5 * s) for a in range(-220, 230, 70) for e in (-1, 1)]
    c = (206, 134, 70); f = lambda a, b: (x + a * s, y - 14 * s + b * s); poly(im, [f(-150, 0), f(-226, -60), f(-206, 0), f(-226, 60)], mix(c, INK, .25)); poly(im, [f(190, 0), f(140, -52), f(30, -80), f(-90, -56), f(-170, -10), f(-170, 12), f(-90, 56), f(30, 76), f(140, 48)], c); [line(im, f(-90 + 56 * k, -42), f(-60 + 56 * k, 42), mix(c, INK, .4), 9 * s) for k in range(4)]; circ(im, f(138, -14), 13 * s, WHITE); circ(im, f(138, -14), 7 * s, INK); [circ(im, f(a, b), 25 * s, (250, 226, 110)) for a, b in ((-250, 74), (252, 70))]; [circ(im, f(a, b), 17 * s, (252, 240, 170)) for a, b in ((-250, 74), (252, 70))]
    pts(im, x - 4 * s, y - 14 * s, 124 * s, 46 * s, hg, 9 * s)
    if vapor: [pline(im, [(x + a * s + 14 * math.sin(z * .06 + t * 3 + a), y - 110 * s - z * s) for z in range(0, 110, 12)], (240, 236, 230), 6 * s) for a in (-90, 10, 110)]
def madeira(im): im[:] = _mad()
@lru_cache(1)
def _mad():
    im = np.zeros((H, W, 3), np.uint8); r = np.random.RandomState(2)
    for k in range(7): rrect(im, 0, k * 156, W, k * 156 + 154, 0, mix((104, 62, 40), (78, 44, 32), (k * 3 % 5) / 5)); [line(im, (r.uniform(0, W), k * 156 + r.uniform(10, 144)), (r.uniform(0, W), k * 156 + r.uniform(10, 144)), (88, 52, 36), 2) for _ in range(0)]; [pline(im, [(x, k * 156 + 30 + 34 * j + 7 * math.sin(x / 130 + j * 2 + k)) for x in range(0, W + 40, 40)], mix((104, 62, 40), INK, .22), 3) for j in range(4)]
    return im
def mochila(im, x, y, s=1.0, q=.3, c=(230, 110, 70)):
    """mochila transparente que enche de mercúrio (q de 0 a 1)"""
    arc(im, (x, y - 130 * s), 46 * s, 44 * s, 180, 360, mix(c, INK, .3), 16 * s); rrect(im, x - 108 * s, y - 130 * s, x + 108 * s, y + 130 * s, 50 * s, mix(c, INK, .3)); rrect(im, x - 94 * s, y - 116 * s, x + 94 * s, y + 116 * s, 42 * s, mix(c, BG, .72)); g = np.random.RandomState(6)
    for k in range(int(90 * clamp(q))): yy = y + 98 * s - 200 * s * (k / 90); circ(im, (x + g.uniform(-76, 76) * s, yy), 11 * s, (70, 82, 108)); circ(im, (x + g.uniform(-76, 76) * s, yy + 3), 9 * s, (222, 230, 242))
    rrect(im, x - 60 * s, y + 20 * s, x + 60 * s, y + 100 * s, 16 * s, c); line(im, (x - 44 * s, y + 42 * s), (x + 44 * s, y + 42 * s), YELLOW, 7 * s)
def tela(im, x0, y0, x1, y1, t=0.0, fn=None, c=(40, 46, 74)):
    """tela com um desenho animado passando"""
    rrect(im, x0 - 22, y0 - 22, x1 + 22, y1 + 22, 26, c); v = im[int(y0):int(y1), int(x0):int(x1)]; b = np.zeros((H, W, 3), np.uint8); fn(b, t); v[:] = cv2.resize(b, (v.shape[1], v.shape[0]), interpolation=cv2.INTER_AREA); rrect(im, x0, y1 - 26, x1, y1 - 14, 5, (70, 78, 100)); rrect(im, x0, y1 - 26, x0 + (x1 - x0) * ((t * .05) % 1), y1 - 14, 5, YELLOW)
def curtinha(b, t): margem(b, t, 1); canoa(b, 700 + 30 * t % 700, 790, 1.5, t, 0, 1, n=2); _E.balsa_(b, 1500, 700, .8, t)
def play(im, x, y, s=1.0, c=YELLOW): circ(im, (x, y), 90 * s, c); poly(im, [(x - 28 * s, y - 46 * s), (x + 52 * s, y), (x - 28 * s, y + 46 * s)], INK)
def prancha(im, x, y, w, h, fn, c=(250, 246, 234), a=0):
    """quadro de storyboard preso com fita"""
    rrect(im, x - w / 2 + 6, y - h / 2 + 9, x + w / 2 + 6, y + h / 2 + 9, 6, (10, 14, 30)); rrect(im, x - w / 2, y - h / 2, x + w / 2, y + h / 2, 6, c); b = np.zeros((H, W, 3), np.uint8); fn(b); hh = int((w - 28) * 9 / 16); im[int(y - h / 2 + 14):int(y - h / 2 + 14) + hh, int(x - w / 2 + 14):int(x - w / 2 + 14) + int(w - 28)] = cv2.resize(b, (int(w - 28), hh), interpolation=cv2.INTER_AREA); [line(im, (x - w / 2 + 24, y + h / 2 - 16 - 16 * k), (x + w / 2 - 24 - 60 * k, y + h / 2 - 16 - 16 * k), (180, 176, 168), 4) for k in range(2)]; poly(im, [(x - 34, y - h / 2 - 10), (x + 34, y - h / 2 - 16), (x + 36, y - h / 2 + 8), (x - 32, y - h / 2 + 14)], (240, 214, 120))
def tiy(cx, cy, k): return [_E.bpt(a, b, cx, cy, k) for a, b in ((4.2, -64.1), (3.7, -62.8), (2.4, -61.8), (1.3, -62.4), (.3, -63.8), (-.1, -65.6), (.8, -65.6), (1.4, -64.3), (2.4, -63.5), (3.4, -64.2))]
def estante(im, x, y, s=1.0, t=0.0, q=(1, 1, 1)):
    """a floresta vista como depósito: madeira, terra e ouro na prateleira"""
    m = (120, 80, 54); [rrect(im, x + e * 420 * s - 14 * s, y - 330 * s, x + e * 420 * s + 14 * s, y + 210 * s, 4, m) for e in (-1, 1)]; [rrect(im, x - 420 * s, y + a * s, x + 420 * s, y + (a + 24) * s, 3, mix(m, WHITE, .1)) for a in (-330, 186)]
    def et(X): poly(im, [(X - 56 * s, y + 90 * s), (X + 56 * s, y + 90 * s), (X + 56 * s, y + 146 * s), (X - 56 * s, y + 146 * s)], YELLOW); T(im, 'R$', X, y + 118 * s, int(46 * s), INK, 'anton')
    if q[0] > .05: [(rrect(im, x + (-380 + 6 * k) * s, y + (20 - 62 * k) * s, x + (-170 - 6 * k) * s, y + (76 - 62 * k) * s, 26 * s, (150, 98, 60)), ell(im, (x + (-190 - 6 * k) * s, y + (48 - 62 * k) * s), 20 * s, 27 * s, (222, 178, 124))) for k in range(3)]; et(x - 270 * s)
    if q[1] > .05: poly(im, [(x - 120 * s, y + 76 * s), (x - 60 * s, y - 60 * s), (x + 10 * s, y - 104 * s), (x + 70 * s, y - 50 * s), (x + 124 * s, y + 76 * s)], BARRO); _E.graos(im, x, y + 20 * s, .55 * s, 16, 4, (210, 150, 96)); et(x)
    if q[2] > .05: [poly(im, [(x + (a - 60) * s, y + b * s), (x + (a - 42) * s, y + (b - 50) * s), (x + (a + 42) * s, y + (b - 50) * s), (x + (a + 60) * s, y + b * s)], c) for a, b, c in ((210, 76, GOLD), (334, 76, mix(GOLD, WHITE, .15)), (272, 22, mix(GOLD, WHITE, .3)))]; et(x + 272 * s)
def capimz(im, x, y, s=1.0, t=0.0, c=(120, 180, 76)): [line(im, (x + 9 * k * s, y), (x + (16 * k + 5 * math.sin(t * 2 + k)) * s, y - (60 - 6 * abs(k)) * s), c, 6 * s) for k in range(-4, 5)]
def arbz(im, x, y, s=1.0, c=(74, 160, 84)): line(im, (x, y), (x, y - 50 * s), BROWN, 10 * s); [circ(im, (x + a * s, y - b * s), r * s, mix(c, WHITE, .05 * k)) for k, (a, b, r) in enumerate(((-36, 62, 36), (36, 62, 36), (0, 92, 44)))]
def sucess(im, q, t=0.0):
    """a cratera do garimpo coberta pela mata (q de 0 a 1)"""
    _E.cratera(im); rrect(im, 0, 0, W, 392, 0, (0, 0, 0)) if 0 else None; layer(im, clamp(q * 1.5) * .8, lambda v: rrect(v, 0, 440, W, H, 0, (74, 128, 66))); r = np.random.RandomState(7)
    for k in range(34): a = .04 + .22 * r.rand(); x, y = r.uniform(0, W), 480 + 370 * (k / 34); z = P(q, a, .2); capimz(im, x, y, 1.25 * z, t) if z > .05 else None
    for k in range(17): a = .30 + .22 * r.rand(); x, y = r.uniform(40, W - 40), 500 + 330 * (k / 17); z = P(q, a, .2); arbz(im, x, y, 1.15 * z) if z > .05 else None
    for k in range(9): a = .55 + .25 * r.rand(); x, y = 110 + 212 * k + r.uniform(-50, 50), 560 + 220 * ((k * 4) % 9) / 9; z = P(q, a, .25); _E.gigante(im, x, y, 330 * z, 1.0 * z, (34, 116, 70)) if z > .05 else None
def aldeia(im, x, y, s=1.0): _E.shabono(im, x, y, s)
def cabelo(im, x, y, s=1.0, t=0.0): [pline(im, [(x + (a + 22 * math.sin(z / 60 + a)) * s, y + (z - 170) * s) for z in range(0, 350, 20)], (34, 24, 26), 9 * s) for a in range(-50, 60, 16)]; rrect(im, x - 74 * s, y - 40 * s, x + 74 * s, y + 4 * s, 8 * s, (240, 214, 120))
def crianca(im, x, y, s=1.0, t=0.0, i=2, mood='neutro'): _E.indig(im, x, y, s * .68, t, i, 'parado', 1, mood)
def papelp(im, q=1.0, tit='PAS 2 · 2024', sub='ITEM 84', x0=300, x1=1620, y0=150, y1=820):
    """folha de prova"""
    layer(im, q, lambda v: (rrect(v, x0 + 12, y0 + 16, x1 + 12, y1 + 16, 8, (6, 10, 24)), rrect(v, x0, y0, x1, y1, 8, (250, 247, 238)), rrect(v, x0, y0, x1, y0 + 84, 8, YELLOW), T(v, tit, x0 + 40, y0 + 42, 54, INK, 'anton', 1, 'lc'), T(v, sub, x1 - 40, y0 + 42, 54, INK, 'anton', 1, 'rc')))
def olhoz(im, x, y, s=1.0): pt = [(x + 130 * s * math.cos(a), y - 64 * s * math.sin(a)) for a in np.linspace(0, 6.28, 40)]; poly(im, pt, WHITE); circ(im, (x, y), 48 * s, (90, 60, 40)); circ(im, (x, y), 24 * s, INK); circ(im, (x + 14 * s, y - 16 * s), 9 * s, WHITE)
def mapapq(im, cx, cy, k, on=1.0):
    _E.brasil(im, cx, cy, k, (34, 92, 74), (110, 190, 150)); p = tiy(cx, cy, k); poly(im, p, mix((34, 92, 74), YELLOW, on)); poly(im, p, WHITE, 3)
def aneljoia(im, x, y, s=1.0, t=0.0): arc(im, (x, y), 100 * s, 100 * s, 0, 360, mix(GOLD, BROWN, .4), 36 * s); arc(im, (x, y), 100 * s, 100 * s, 0, 360, GOLD, 27 * s); arc(im, (x, y), 106 * s, 106 * s, 200, 280, WHITE, 7 * s); poly(im, [(x - 46 * s, y - 118 * s), (x - 26 * s, y - 146 * s), (x + 26 * s, y - 146 * s), (x + 46 * s, y - 118 * s), (x, y - 72 * s)], CYAN); poly(im, [(x - 26 * s, y - 146 * s), (x + 26 * s, y - 146 * s), (x, y - 118 * s)], WHITE)
def teco(im, x, y, s=1.0, t=0.0, d=1, c=(236, 238, 232)):
    """aviãozinho de pista clandestina"""
    f = lambda a, b: (x + d * a * s, y + b * s + 5 * math.sin(t * 3) * s); poly(im, [f(-150, -20), f(-196, -72), f(-164, -72), f(-110, -26)], RED); poly(im, [f(-160, -14), f(-40, -36), f(60, -40), f(118, -12), f(118, 14), f(50, 30), f(-60, 26)], c); poly(im, [f(8, -38), f(24, -66), f(66, -62), f(82, -30)], (110, 170, 200)); poly(im, [f(-46, -64), f(74, -76), f(80, -64), f(-40, -52)], mix(c, INK, .28)); line(im, f(-120, 2), f(90, -4), RED, 7 * s); [(line(im, f(a, 24), f(a, 48), INK, 6 * s), circ(im, f(a, 54), 13 * s, INK)) for a in (-20, 76)]; ell(im, f(124, 0), 5 * s, (46 * abs(math.sin(t * 40)) + 6) * s, (190, 196, 206)); circ(im, f(120, 0), 8 * s, INK)
