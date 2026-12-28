# Desenhos de "A canção do africano" (PAS 2): interior da senzala com luz que se apaga (senzin, penumbra), braseiro com brasas que acendem (brasei, brasas6), homem sentado que canta (hom), mãe com bebê (maeb: embala, esconde, beija, aperta), bebê (bebe),
# homem deitado na esteira (deitz), terra de lá (afr: dia, tarde com Vênus), roda de dança (danca), condor, versos na placa (verso), estrofes em barras (estrofes), rimas com letras (rimas), sílabas nos dedos (sete).
# Uso: from base import *; from senzala_noite import *. Regra: pessoas escravizadas com dignidade, sem castigo na tela. Servem para O caso da vara, Cancros Sociais, Maria Teresa, Lei 10.639 e textos sobre escravidão.
from base import *
import engine as _E, fazenda_1850 as _F
from fazenda_1850 import fg, casagz, senz, fazenda, matan, mundo2, chainz, FG
BRASA, CINZA_, LINHO, BARRO_ = (255, 132, 44), (120, 104, 108), (226, 208, 172), (150, 84, 52)
FG.update(af1=(SKINS[0], (236, 160, 50), (196, 60, 50), None), af2=(SKINS[2], (40, 150, 140), (236, 160, 50), None), af3=(SKINS[0], (206, 60, 70), (240, 214, 150), None), af4=(SKINS[2], (120, 90, 200), (206, 60, 70), None), hom=(SKINS[0], LINHO, (134, 112, 84), None), mae=(SKINS[2], (176, 90, 74), (150, 120, 120), None))
_F.SAIA = _F.SAIA + ('af2', 'af4', 'mae')
# ---------- interior ----------
@lru_cache(2)
def _base(porta=1):
    r = np.random.RandomState(6); im = np.array(grad((132, 92, 66), (112, 74, 54))); 
    for _ in range(260): p = (r.uniform(0, W), r.uniform(120, 760)); ell(im, p, r.uniform(16, 90), r.uniform(8, 34), mix((126, 86, 62), INK if r.rand() < .5 else WHITE, r.uniform(.03, .13)), r.uniform(-20, 20))
    for cx, cy, w, h in ((250, 330, 150, 110), (980, 240, 170, 90), (1240, 560, 120, 120)):   # taipa à mostra
        P_ = [(cx + w * math.cos(a) * r.uniform(.75, 1.05), cy + h * math.sin(a) * r.uniform(.75, 1.05)) for a in np.linspace(0, 6.2, 16)]; poly(im, P_, (74, 48, 38)); [line(im, (cx - w * .72, cy + e), (cx + w * .72, cy + e + 5), (150, 108, 70), 9) for e in (-44, 0, 44)]; [line(im, (cx + e, cy - h * .7), (cx + e + 4, cy + h * .7), (128, 90, 60), 9) for e in (-70, 0, 70)]
    for _ in range(16): x, y = r.uniform(0, W), r.uniform(560, 740); ell(im, (x, y), r.uniform(50, 120), r.uniform(16, 44), (84, 70, 60))   # umidade
    if porta:
        rrect(im, 1610, 250, 1850, 800, 4, (70, 44, 34)); v = im[270:790, 1632:1830]; v[:] = grad((16, 20, 58), (50, 52, 104), 520)[:, :198]; [circ(im, (r.uniform(1636, 1826), r.uniform(276, 640)), r.uniform(1.4, 3.4), WHITE) for _ in range(26)]; circ(im, (1740, 350), 34, (240, 236, 214)); circ(im, (1754, 342), 30, (22, 26, 66)); poly(im, [(1632, 790), (1632, 700), (1700, 676), (1770, 700), (1830, 670), (1830, 790)], (20, 28, 48)); poly(im, [(1610, 250), (1660, 236), (1660, 820), (1610, 800)], (112, 74, 50)); [line(im, (1612, y), (1658, y + 4), (84, 54, 38), 4) for y in (380, 520, 660)]
    poly(im, [(-10, H + 10), (-10, 770), (400, 752), (1000, 764), (1500, 750), (W + 10, 768), (W + 10, H + 10)], (104, 70, 50))
    for _ in range(170): ell(im, (r.uniform(0, W), r.uniform(784, H)), r.uniform(8, 40), r.uniform(2, 8), mix((104, 70, 50), INK if r.rand() < .55 else WHITE, r.uniform(.05, .16)))
    bgfill(im, (58, 38, 32), 0, 96); [line(im, (x, 0), (x - 60, 104), (92, 62, 44), 18) for x in range(20, W + 80, 190)]; [line(im, (x, r.randint(20, 60)), (x + r.randint(-14, 14), r.randint(96, 150)), (150, 116, 66), 4) for x in range(0, W, 13)]; rrect(im, 0, 84, W, 108, 0, (78, 52, 38))
    return im
@lru_cache(2)
def _luzm(bx=960, by=770): yy, xx = np.mgrid[0:H:4, 0:W:4]; d = np.sqrt(((xx - bx) / 900.) ** 2 + ((yy - by) / 640.) ** 2); return cv2.resize(np.exp(-d ** 2 * 1.6).astype(np.float32), (W, H))[..., None]
@lru_cache(26)
def _lit(n, porta, bx):
    q = n / 20; m = _luzm(bx, 770); b = _base(porta).astype(np.float32); amb = np.array((.30, .30, .46)) * (1 - .1 * q); c = b * (amb + q * m * np.array((1.12, .84, .60)))
    if porta: c[270:790, 1632:1830] = np.maximum(c[270:790, 1632:1830], b[270:790, 1632:1830] * .85)
    return np.clip(c, 0, 255).astype(np.uint8)
def senzin(im, t=0.0, luz=1.0, porta=1, bx=960):
    """interior da senzala à noite; luz do braseiro 0 a 1"""
    n = int(clamp(luz * (.93 + .07 * math.sin(t * 7) * math.sin(t * 3.1))) * 20); im[:] = _lit(n, porta, bx)
    for x, y0, p in ((420, 110, 0), (1150, 110, .45)):   # goteira
        q = (t * .55 + p) % 1; y = lerp(y0, 800, min(1, (q * 1.35) ** 2)); (ell(im, (x, y), 5, 9, (150, 190, 220)) if q < .72 else ell(im, (x, 806), 60 * (q - .7) * 3, 12 * (q - .7) * 3, mix((104, 74, 60), (150, 190, 220), .5)))
def penumbra(im, q): im[:] = np.clip(im.astype(np.float32) * (1 - q * np.array((.62, .56, .34), np.float32)) + q * np.array((4, 5, 16), np.float32), 0, 255).astype(np.uint8) if q > .01 else im
@lru_cache(1)
def _hl(): yy, xx = np.mgrid[-1:1:200j, -1:1:200j]; a = np.clip(1 - np.sqrt(xx ** 2 + yy ** 2), 0, 1) ** 1.7; o = np.zeros((200, 200, 4), np.uint8); o[..., :3] = (255, 150, 64); o[..., 3] = a * 255; return o
def _halo(im, x, y, r, a): blit(im, _hl(), x, y, a, scale=r / 100)
def brasei(im, x, y, s=1.0, t=0.0, q=1.0):
    """braseiro de barro; q = força do fogo (0: só cinza e fumaça)"""
    if q > .05: _halo(im, x, y - 80 * s, (300 + 10 * math.sin(t * 8)) * s, .55 * q)
    ell(im, (x, y + 8 * s), 124 * s, 22 * s, (36, 24, 26)); [line(im, (x + e * 66 * s, y - 22 * s), (x + e * 84 * s, y + 8 * s), (90, 52, 40), 15 * s) for e in (-1, 1)]
    ell(im, (x, y - 66 * s), 122 * s, 26 * s, (110, 62, 44)); ell(im, (x, y - 66 * s), 104 * s, 19 * s, (50, 30, 30))
    if q > .04: _E.fire(im, x, y - 58 * s, 1.12 * s * (.35 + .65 * q), t); _E.fire(im, x - 42 * s, y - 60 * s, .55 * s * q, t + 1.3); _E.fire(im, x + 44 * s, y - 60 * s, .6 * s * q, t + 2.1)
    else: _E.smoke(im, x, y - 80 * s, .6 * s, t, (150, 140, 150), 5, 14)
    for k, a in enumerate((-74, -46, -16, 14, 44, 74)): z = .5 + .5 * math.sin(t * 3 + k * 1.9); ell(im, (x + a * s, y - (64 - 6 * (k % 2)) * s), 20 * s, 12 * s, mix((86, 70, 74), mix((230, 70, 30), (255, 190, 70), z), max(q, .10 * z)))
    poly(im, [(x + 122 * s * math.cos(a), y - 66 * s + 26 * s * math.sin(a)) for a in np.linspace(0, math.pi, 16)] + [(x - 74 * s, y - 8 * s), (x + 74 * s, y - 8 * s)], BARRO_); pline(im, [(x + 122 * s * math.cos(a), y - 66 * s + 26 * s * math.sin(a)) for a in np.linspace(0, math.pi, 16)], (190, 116, 76), 6 * s); [ell(im, (x + a * s, y - 26 * s), 9 * s, 6 * s, mix((60, 34, 30), BRASA, q)) for a in (-44, 0, 44)]
    if q > .2: [circ(im, (x + 60 * s * math.sin(k * 2.4 + t), y - (90 + 260 * ((t * .32 + k / 7) % 1)) * s), 3.6 * s * (1 - (t * .32 + k / 7) % 1), (255, 190, 90)) for k in range(7)]
def brasas6(im, x, y, s, n, t=0.0, cs=None, novo=1.0):
    """arco de seis brasas; n acesas (a última com progresso novo)"""
    for k in range(6):
        X, Y = x + (k - 2.5) * 150 * s, y + 16 * s * abs(k - 2.5) ** 1.4; on = k < n; q = novo if k == n - 1 else 1.0; c = cs[k] if cs else BRASA
        if on: layer(im, .34 * q, lambda v: circ(v, (X, Y), (78 + 5 * math.sin(t * 4 + k)) * s, c))
        p = [(X + 50 * s * math.cos(a) * (1 + .13 * math.sin(a * 3 + k)), Y + 36 * s * math.sin(a) * (1 + .10 * math.cos(a * 4 + k))) for a in np.linspace(0, 6.1, 16)]; poly(im, p, mix((66, 54, 62), c, q if on else 0)); poly(im, p, mix((40, 32, 40), INK, .2), 4 * s)
        if on: ell(im, (X - 8 * s, Y - 6 * s), 24 * s * q, 14 * s * q, mix(c, WHITE, .45)); _E.fire(im, X, Y - 26 * s, .5 * s * q, t + k)
        T(im, str(k + 1), X, Y + 74 * s, int(40 * s), c if on else GREY, 'anton')
# ---------- gente ----------
def _rosto(im, hx, hy, s, sk, mood, t, dx=0.0, dy=0.0, hc=(24, 18, 20)):
    ey = hy + (3 + 4 * dy) * s; bl = t % 3.9 < .13
    for e in (-1, 1):
        cx = hx + (e * 19 + 7 * dx) * s
        if mood in ('dorme', 'canta', 'beija', 'choro') or bl: arc(im, (cx, ey), 9 * s, 6 * s, 10, 170, INK, 4.4 * s)
        elif mood == 'riso': arc(im, (cx, ey + 5 * s), 9 * s, 7 * s, 190, 350, INK, 4.4 * s)
        else: ell(im, (cx, ey), 9 * s, (10 if mood == 'medo' else 7) * s, (238, 234, 230)); circ(im, (cx + 3 * dx * s, ey + 1.5 * dy * s), 5.2 * s, INK); arc(im, (cx, ey - 1 * s), 10 * s, 7 * s, 190, 350, mix(sk, INK, .5), 3.4 * s)
        sl = (6 if mood in ('triste', 'medo', 'choro', 'canta', 'beija') else 0) * s; line(im, (cx - e * 10 * s, ey - 17 * s - sl), (cx + e * 10 * s, ey - 17 * s + sl * .3), hc, 4.6 * s)
    pline(im, [(hx + (2 + 7 * dx) * s, hy + 6 * s), (hx + (7 + 8 * dx) * s, hy + 18 * s), (hx + (-3 + 7 * dx) * s, hy + 19 * s)], mix(sk, INK, .34), 3.4 * s); mx, my = hx + 7 * dx * s, hy + (31 + 2 * dy) * s; lb = mix(sk, (120, 40, 50), .55)
    if mood in ('canta', 'fala'): ell(im, (mx, my), 11 * s, (4 + 7 * abs(math.sin(t * 5.2))) * s, (96, 28, 36))
    elif mood in ('triste', 'choro', 'medo'): arc(im, (mx, my + 6 * s), 11 * s, 6 * s, 195, 345, lb, 4.6 * s)
    elif mood == 'beija': ell(im, (mx, my), 7 * s, 5 * s, lb)
    elif mood == 'riso': arc(im, (mx, my - 5 * s), 14 * s, 10 * s, 12, 168, lb, 5 * s)
    else: line(im, (mx - 9 * s, my), (mx + 9 * s, my), lb, 4.6 * s)
    if mood in ('choro', 'canta'):
        for e in (-1, 1): q = (t * .6 + (e > 0) * .5) % 1; X = hx + (e * 21 + 7 * dx) * s; Y = ey + (8 + 40 * q) * s; layer(im, .9 * (1 - q * .6), lambda v: (ell(v, (X, Y), 4.4 * s, 7 * s, (170, 214, 240))))
def _seg(im, p, c, w): pline(im, p, c, w); [circ(im, a, w / 2, c) for a in p]
def hom(im, x, y, s=1.0, mood='canta', t=0.0, act='peito', dx=0.0, dy=0.0):
    """homem sentado no chão, de pernas cruzadas (chão em y; cerca de 300 s de altura). act: peito joelhos ceu"""
    sk = SKINS[0]; dk = mix(sk, INK, .16); pn = (128, 106, 80); z = 3 * math.sin(t * 2.2) * s; b = 2.5 * math.sin(t * 2.2) * s
    ell(im, (x, y + 6 * s), 150 * s, 18 * s, (40, 28, 30))
    [_seg(im, [(x + e * 34 * s, y - 46 * s), (x + e * 112 * s, y - 36 * s), (x - e * 8 * s, y - 12 * s)], mix(pn, INK, .12 * (e > 0)), 42 * s) for e in (-1, 1)]; [ell(im, (x - e * 36 * s, y - 6 * s), 27 * s, 11 * s, dk) for e in (-1, 1)]
    poly(im, [(x - 52 * s, y - 40 * s), (x + 52 * s, y - 40 * s), (x + 62 * s + z * .4, y - 178 * s - b), (x - 62 * s + z * .4, y - 178 * s - b)], LINHO); rrect(im, x - 66 * s + z * .4, y - 194 * s - b, x + 66 * s + z * .4, y - 140 * s - b, 27 * s, LINHO); sy = y - 170 * s - b
    poly(im, [(x - 17 * s, sy - 22 * s), (x + 17 * s, sy - 22 * s), (x + 2 * s, sy + 26 * s)], sk); [line(im, (x + a * s, y - 52 * s), (x + (a * 1.1 + 4) * s, sy + 40 * s), mix(LINHO, INK, .12), 3.4 * s) for a in (-30, 26)]; ell(im, (x + 30 * s, y - 74 * s), 13 * s, 10 * s, (196, 160, 120))
    hx, hy = x + (12 * dx) * s + z, y - 246 * s - b + 8 * dy * s; rrect(im, x - 15 * s + z * .6, sy - 44 * s, x + 15 * s + z * .6, sy - 6 * s, 9 * s, dk)
    [circ(im, (hx + 43 * s * math.cos(a), hy - 14 * s + 41 * s * math.sin(a)), 15 * s, (26, 19, 22)) for a in np.linspace(math.pi * .96, math.pi * 2.04, 13)]; circ(im, (hx, hy - 22 * s), 42 * s, (26, 19, 22)); [circ(im, (hx + e * 45 * s, hy + 4 * s), 10 * s, dk) for e in (-1, 1)]; ell(im, (hx, hy + 2 * s), 45 * s, 50 * s, sk); poly(im, [(hx + 46 * s * math.cos(a), hy - 17 * s + 34 * s * math.sin(a)) for a in np.linspace(math.pi, 2 * math.pi, 16)] + [(hx + 26 * s, hy - 27 * s), (hx, hy - 31 * s), (hx - 26 * s, hy - 27 * s)], (26, 19, 22)); _rosto(im, hx, hy, s, sk, mood, t, dx, dy)
    cm = mix(LINHO, INK, .13); L_, R_ = (x - 58 * s, sy + 6 * s), (x + 58 * s, sy + 6 * s)
    def br(a, b_, c): _seg(im, [a, b_], cm, 32 * s); _seg(im, [lp2(b_, c, .25), c], dk, 21 * s); circ(im, c, 14 * s, sk)
    if act == 'peito': br(L_, (x - 92 * s, sy + 74 * s), (x - 98 * s, y - 52 * s)); br(R_, (x + 92 * s, sy + 74 * s), (x + 12 * s, sy + (44 + 3 * math.sin(t * 2.2)) * s))
    elif act == 'ceu': br(L_, (x - 92 * s, sy + 74 * s), (x - 98 * s, y - 52 * s)); br(R_, (x + 108 * s, sy - 2 * s), (x + 150 * s, sy - (76 + 4 * math.sin(t * 2)) * s))
    else: br(L_, (x - 92 * s, sy + 74 * s), (x - 98 * s, y - 50 * s)); br(R_, (x + 92 * s, sy + 74 * s), (x + 98 * s, y - 50 * s))
def bebe(im, x, y, s=1.0, t=0.0, a=-14, c=(240, 226, 196), rosto=True):
    """bebê enrolado, dormindo"""
    r = math.radians(a); f = lambda p, q: (x + (p * math.cos(r) - q * math.sin(r)) * s, y + (p * math.sin(r) + q * math.cos(r)) * s); ell(im, f(26, 0), 86 * s, 40 * s, c, a); [pline(im, [f(p, -34 + abs(p - 40) * .1), f(p - 14, 0), f(p, 32)], mix(c, INK, .13), 4 * s) for p in (10, 46, 80)]
    h = f(-58, -4); circ(im, h, 37 * s, c); circ(im, h, 30 * s, SKINS[0])
    if rosto: circ(im, (h[0], h[1] - 20 * s), 15 * s, (28, 20, 22)); circ(im, (h[0], h[1] - 2 * s), 26 * s, SKINS[0]); [arc(im, (h[0] + e * 10 * s, h[1]), 6 * s, 4 * s, 10, 170, INK, 3 * s) for e in (-1, 1)]; ell(im, (h[0], h[1] + 13 * s), 4.4 * s, (3 + 1.2 * math.sin(t * 2)) * s, (120, 44, 52)); [layer(im, .3, lambda v, e=e: circ(v, (h[0] + e * 15 * s, h[1] + 9 * s), 5 * s, (220, 110, 100))) for e in (-1, 1)]
def maeb(im, x, y, s=1.0, mood='sereno', t=0.0, act='embala', d=-1, xale=(196, 84, 74), nen=True):
    """mãe sentada no chão com o filho no colo (chão em y). act: embala esconde beija aperta"""
    sk = SKINS[2]; dk = mix(sk, INK, .16); c = (92, 126, 150); sa = (120, 88, 104); r = 7 * math.sin(t * 1.6) * s if act == 'embala' else 1.6 * math.sin(t * 2) * s; x0 = x; x += r
    ell(im, (x0, y + 8 * s), 172 * s, 20 * s, (40, 28, 30)); poly(im, [(x - 54 * s, y - 100 * s), (x + 54 * s, y - 100 * s), (x0 + 150 * s, y - 46 * s), (x0 + 166 * s, y), (x0 - 166 * s, y), (x0 - 150 * s, y - 46 * s)], sa); [pline(im, [(x + a * .35 * s, y - 94 * s), (x0 + a * s, y - 6 * s)], mix(sa, INK, .18), 5 * s) for a in (-110, -50, 50, 110)]; ell(im, (x0 + d * 120 * s, y - 2 * s), 26 * s, 10 * s, dk)
    poly(im, [(x - 48 * s, y - 90 * s), (x + 48 * s, y - 90 * s), (x + 54 * s, y - 184 * s), (x - 54 * s, y - 184 * s)], c); rrect(im, x - 58 * s, y - 200 * s, x + 58 * s, y - 146 * s, 26 * s, c); sy = y - 178 * s; ell(im, (x, sy - 18 * s), 24 * s, 14 * s, sk)
    lean = {'embala': (.45, 8), 'esconde': (.5, 6), 'beija': (.95, 40), 'aperta': (.35, 10)}[act]; bx, by = x + d * 6 * s, y - (104 if act != 'aperta' else 122) * s; hx, hy = x + d * lean[0] * 34 * s, y - 250 * s + lean[1] * s; rrect(im, min(x, hx) - 13 * s, hy + 24 * s, max(x, hx) + 13 * s, sy, 9 * s, dk)
    circ(im, (hx - d * 44 * s, hy + 6 * s), 9 * s, dk); ell(im, (hx, hy + 2 * s), 43 * s, 49 * s, sk); _rosto(im, hx, hy, s, sk, mood, t, d * .8, 1.0)
    tc = (240, 214, 160); poly(im, [(hx + 47 * s * math.cos(a), hy - 13 * s + 46 * s * math.sin(a)) for a in np.linspace(math.pi * .98, math.pi * 2.02, 18)] + [(hx + 28 * s, hy - 27 * s), (hx - 28 * s, hy - 27 * s)], tc); [arc(im, (hx, hy - 8 * s), 40 * s, (34 + 8 * k) * s, 205, 335, mix(tc, (190, 90, 60), .6), 4 * s) for k in range(2)]; [ell(im, (hx - d * (40 + 8 * k) * s, hy - (34 - 14 * k) * s), 17 * s, 11 * s, tc, 30 * d) for k in range(2)]
    if nen:
        if act == 'esconde': bebe(im, bx, by, s * .98, t, 12 * -d, rosto=True) if d < 0 else bebe(im, bx, by, s * .98, t, -12)
        else: bebe(im, bx, by, s * .98, t, 12 if d < 0 else -12)
    cm = mix(c, INK, .14)
    def br(e, m, h): a = (x + e * 52 * s, sy + 8 * s); _seg(im, [a, m], cm, 31 * s); _seg(im, [lp2(m, h, .2), h], dk, 21 * s); circ(im, h, 13 * s, sk)
    if act == 'esconde':
        q = eio(ramp(t % 1000, 0, .01)); poly(im, [(bx - 104 * s, by - 18 * s), (bx - 70 * s, by - 56 * s), (bx + 10 * s, by - 58 * s), (bx + 96 * s, by - 34 * s), (bx + 122 * s, by + 34 * s), (bx + 30 * s, by + 50 * s), (bx - 86 * s, by + 40 * s)], xale); [pline(im, [(bx + (a - 20) * s, by - 48 * s), (bx + a * s, by - 4 * s), (bx + (a - 14) * s, by + 38 * s)], mix(xale, INK, .2), 5 * s) for a in (-50, 0, 50)]
        br(-d, (x - d * 96 * s, y - 110 * s), (bx - d * 60 * s, by + 22 * s)); br(d, (x + d * 100 * s, y - 128 * s), (bx + d * 44 * s, by - 34 * s))
    elif act == 'beija': br(-d, (x - d * 94 * s, y - 104 * s), (bx + d * 10 * s, by + 34 * s)); br(d, (x + d * 100 * s, y - 116 * s), (bx + d * 66 * s, by + 26 * s))
    elif act == 'aperta': br(-d, (x - d * 88 * s, y - 116 * s), (bx + d * 30 * s, by - 16 * s)); br(d, (x + d * 92 * s, y - 128 * s), (bx - d * 20 * s, by + 30 * s))
    else: br(-d, (x - d * 94 * s, y - 104 * s), (bx + d * 30 * s, by + 36 * s)); br(d, (x + d * 100 * s, y - 116 * s), (bx + d * 74 * s, by + 28 * s))
def esteira(im, x, y, w, s=1.0): poly(im, [(x - w, y - 16 * s), (x + w, y - 16 * s), (x + w + 34 * s, y + 24 * s), (x - w - 34 * s, y + 24 * s)], (190, 154, 94)); [line(im, (x - w + 40 * s * k, y - 16 * s), (x - w - 34 * s + 40 * s * k * (2 * w + 68 * s) / (2 * w), y + 24 * s), (152, 118, 68), 4 * s) for k in range(int(2 * w / (40 * s)) + 1)]
def deitz(im, x, y, s=1.0, mood='dorme', t=0.0):
    """homem deitado de lado na esteira (chão em y), cabeça à esquerda"""
    sk = SKINS[0]; b = 3 * math.sin(t * 1.5) * s; esteira(im, x, y, 270 * s, s); _seg(im, [(x + 70 * s, y - 44 * s), (x + 168 * s, y - 62 * s), (x + 240 * s, y - 22 * s)], (128, 106, 80), 46 * s); ell(im, (x + 262 * s, y - 14 * s), 25 * s, 12 * s, mix(sk, INK, .15)); poly(im, [(x - 128 * s, y - 96 * s - b), (x - 20 * s, y - 92 * s - b), (x + 90 * s, y - 72 * s), (x + 96 * s, y - 16 * s), (x - 130 * s, y - 14 * s)], LINHO)
    ell(im, (x - 176 * s, y - 8 * s), 74 * s, 15 * s, (156, 118, 84)); hx, hy = x - 182 * s, y - 62 * s; [circ(im, (hx + 44 * s * math.cos(a), hy + 42 * s * math.sin(a)), 14 * s, (26, 19, 22)) for a in np.linspace(math.pi * .62, math.pi * 1.62, 11)]; circ(im, (hx, hy), 46 * s, sk); poly(im, [(hx + 47 * s * math.cos(a), hy + 47 * s * math.sin(a)) for a in np.linspace(math.pi * .60, math.pi * 1.60, 16)] + [(hx - 12 * s, hy - 24 * s), (hx - 26 * s, hy), (hx - 22 * s, hy + 26 * s)], (26, 19, 22))
    for e in (-1, 1):
        q = (hx + 8 * s, hy + e * 17 * s)
        if mood == 'dorme': line(im, (q[0], q[1] - 8 * s), (q[0] + 3 * s, q[1] + 8 * s), INK, 4.4 * s)
        else: ell(im, q, 7.5 * s, 9.5 * s, WHITE); circ(im, (q[0] + 1.5 * s, q[1]), 5 * s, INK)
    line(im, (hx + 30 * s, hy - 7 * s), (hx + 30 * s, hy + 8 * s), mix(sk, (120, 40, 50), .5), 4.4 * s); _seg(im, [(x - 96 * s, y - 74 * s - b), (x - 40 * s, y - 34 * s), (x - 118 * s, y - 24 * s)], mix(LINHO, INK, .13), 28 * s); circ(im, (x - 126 * s, y - 24 * s), 14 * s, sk)
# ---------- a terra de lá ----------
@lru_cache(3)
def _afr(k):
    a, b = (((250, 178, 92), (255, 232, 170)), ((52, 34, 92), (244, 134, 92)), ((22, 22, 66), (104, 60, 112)))[k]; im = np.array(grad(a, b)); m = lambda c: mix(c, ((255, 220, 150), (74, 36, 84), (30, 24, 66))[k], (.08, .5, .66)[k])
    if k: r = np.random.RandomState(4); [circ(im, (r.uniform(0, W), r.uniform(0, 420)), r.uniform(1, 2.8), mix(b, WHITE, .7)) for _ in range(60 if k == 1 else 170)]
    for j, (y, c) in enumerate(((600, (226, 168, 98)), (690, (210, 142, 80)), (800, (184, 112, 62)))): poly(im, [(-10, H + 10)] + [(x, y + 40 * math.sin(x / (270 + 60 * j) + 2 * j) + 12 * math.sin(x / 96 + j)) for x in range(-10, W + 40, 20)] + [(W + 10, H + 10)], m(c))
    return im
def afr(im, t=0.0, k=0, palm=True):
    """a terra de lá na canção: 0 dia de sol, 1 tarde com Vênus, 2 noite"""
    im[:] = _afr(k)
    if k == 0: sun(im, 1540, 230, 92, t, (255, 244, 190)); [layer(im, .28, lambda v, j=j: ell(v, ((j * 331 + t * 90) % (W + 200) - 100, 650 + 34 * (j % 5)), 74, 5, (255, 240, 200))) for j in range(9)]
    if palm: [_E.palmeira_(im, x, y, z, t, mix((60, 130, 70), (40, 24, 70), (0, .55, .7)[k])) for x, y, z in ((210, 700, 1.35), (330, 716, 1.0), (1700, 716, 1.2))]
def venus(im, x, y, s, t): [layer(im, a, lambda v, r=r: circ(v, (x, y), r * s * (1 + .06 * math.sin(t * 4)), (255, 240, 200))) for r, a in ((64, .12), (40, .2))]; [poly(im, [(x + L * s * math.cos(b), y + L * s * math.sin(b)), (x + 5 * s * math.cos(b + 1.57), y + 5 * s * math.sin(b + 1.57)), (x - 5 * s * math.cos(b + 1.57), y - 5 * s * math.sin(b + 1.57))], WHITE) for b, L in ((0, 46), (1.571, 60), (3.142, 46), (4.712, 60))]; circ(im, (x, y), 13 * s, WHITE)
def danca(im, t, y=820, s=1.0, xs=(430, 700, 1220, 1490)):
    """roda de dança no terreiro"""
    for k, x in enumerate(xs): p = t * 4.6 + k * 1.3; j = 24 * abs(math.sin(p)) * s; ell(im, (x, y + 8), 70 * s, 12 * s, mix((184, 112, 62), INK, .4)); fg(im, x + 22 * math.sin(p * .5), y - j, s, ('af1', 'af2', 'af3', 'af4')[k % 4], 'punho' if math.sin(p * .5) > 0 else 'corre' if k % 2 == 0 else 'aponta', 1 if (k + int(p / 3.14)) % 2 else -1, t * .55 + k, 'riso')
def condor(im, x, y, s=1.0, t=0.0, c=(34, 26, 40)):
    a = 34 * math.sin(t * 2.2)
    for e in (-1, 1):
        P_ = [(0, -10), (90, -56 - a * .5), (210, -78 - a), (330, -50 - a * 1.2)]; B = [(356, -8 - a * 1.2), (318, -6 - a), (322, 24 - a), (276, 12 - a * .9), (270, 42 - a * .8), (226, 22 - a * .7), (150, 34 - a * .3), (60, 34), (0, 30)]; poly(im, [(x + e * p * s, y + q * s) for p, q in P_ + B], c); pline(im, [(x + e * p * s, y + (q + 16) * s) for p, q in P_[1:]], (220, 214, 226), 9 * s)
    ell(im, (x, y + 14 * s), 40 * s, 62 * s, c); poly(im, [(x - 34 * s, y + 60 * s), (x + 34 * s, y + 60 * s), (x + 48 * s, y + 120 * s), (x - 48 * s, y + 120 * s)], c); ell(im, (x, y - 38 * s), 25 * s, 12 * s, WHITE); ell(im, (x, y - 58 * s), 19 * s, 22 * s, (206, 96, 84)); poly(im, [(x - 7 * s, y - 52 * s), (x + 7 * s, y - 52 * s), (x, y - 30 * s)], (250, 226, 170)); [circ(im, (x + e * 9 * s, y - 62 * s), 3.4 * s, INK) for e in (-1, 1)]
# ---------- papel, verso e forma ----------
PLACA = (16, 10, 24); CREME = (255, 240, 212); AMB = (255, 190, 90)
def placa(im, s, x, y, size, c, u, at, maxw=1500):
    q = P(u, at)
    if q <= .02: return
    sp = txt(s, 'anton', size, c); k = min(1, (maxw - 60) / sp.shape[1]); w = sp.shape[1] * k + 64; h = size * k * .74; layer(im, q * .86, lambda v: rrect(v, x - w / 2, y - h, x + w / 2, y + h, 22, PLACA)); pop(im, s, x, y, size, c, u, at, maxw=maxw - 60)
def verso(im, lin, x, y, w, u, ats, size=50, hl=None, q=None, al=.88):
    """versos numa placa escura com fio de brasa; hl = {linha: (instante, cor)}"""
    n = len(lin); lh = size * 1.5; h = n * lh + 44; q0 = P(u, min(ats) - .25) if q is None else q; layer(im, al * q0, lambda v: rrect(v, x - w / 2, y - h / 2, x + w / 2, y + h / 2, 20, PLACA)); layer(im, q0, lambda v: rrect(v, x - w / 2 + 14, y - h / 2 + 18, x - w / 2 + 24, y + h / 2 - 18, 5, BRASA))
    for k, l in enumerate(lin):
        a = P(u, ats[k]) * q0; c = CREME
        if hl and k in hl: c = mix(CREME, hl[k][1], P(u, hl[k][0]))
        T(im, l, x + 12, y - (n - 1) * lh / 2 + k * lh, size, c, 'it' if c == CREME else 'bold', a, maxw=int(w - 90))
ESTR = [6, 6, 4, 4, 4, 4, 6, 6, 6]
def estrofes(im, u, at, y=560, hl=None, x0=250, x1=1670, passo=.12, num=True):
    """as nove estrofes como blocos de linhas; hl: 'n' narrador, 'c' canção, ou índice"""
    wd = (x1 - x0) / 9
    for k, n in enumerate(ESTR):
        q = P(u, at + passo * k); X = x0 + wd * (k + .5); c = ORANGE if n == 6 else CYAN; on = hl is None or (hl == 'n' and n == 6) or (hl == 'c' and n == 4) or hl == k; cc = c if on else mix(c, PLACA, .72)
        if q > .03: layer(im, q, lambda v: ([rrect(v, X - wd * .38, y - 150 + 34 * j, X + wd * (.38 - .1 * ((j * 7 + k) % 3) / 2), y - 130 + 34 * j, 9, cc) for j in range(n)], T(v, str(k + 1), X, y + 92, 44, cc, 'anton') if num else None))
RIMA_ = [('O escravo então foi ', 'deitar-se', 'A'), ('Pois tinha de ', 'levantar-se', 'A'), ('Bem antes do sol ', 'nascer', 'B'), ('E se tardasse, ', 'coitado', 'C'), ('Teria de ser ', 'surrado', 'C'), ('Pois bastava escravo ', 'ser', 'B')]
RCOR = {'A': ORANGE, 'B': CYAN, 'C': GREEN}
def rimas(im, u, ats=None, cor=None, let=None, x=700, y0=215, lh=92, w=1000, size=50, uu=None):
    """a estrofe da prova; cor = {linha: instante} colore o fim do verso; let = {linha: instante} põe a letra"""
    uu = u if uu is None else uu; h = lh * 6 + 50; layer(im, P(u, .1), lambda v: (rrect(v, x - w / 2, y0 - 70, x + w / 2, y0 - 70 + h, 14, (250, 238, 212)), rrect(v, x - w / 2 + 16, y0 - 54, x - w / 2 + 24, y0 - 86 + h, 4, (200, 90, 50)))); fo = font('med', size); fb = font('bold', size)
    for k, (a, b, L) in enumerate(RIMA_):
        q = P(u, (ats[k] if ats else .15 + .08 * k)); Y = y0 + lh * k; X = x - w / 2 + 60; T(im, a, X, Y, size, (54, 36, 44), 'med', q, 'l'); wa = fo.getlength(a); z = P(uu, cor[k]) if cor and k in cor else 0
        if z > .02: layer(im, z, lambda v: rrect(v, X + wa, Y - 36, X + wa + fb.getlength(b) + 30, Y + 40, 12, RCOR[L]))
        T(im, b, X + wa + (10 if z > .5 else 0), Y, size, INK if z > .5 else (54, 36, 44), 'bold' if z > .5 else 'med', q, 'l')
        if let and k in let: z = back(ramp(uu, let[k], .4)); (circ(im, (x + w / 2 - 50, Y), 37 * z, RCOR[L]), T(im, L, x + w / 2 - 50, Y - 2, 52, INK, 'anton', min(1, z))) if z > .05 else None
def sete(im, sil, ats, x, y, w=190, sz=66, u=0.0, fora=()):
    """sílabas que acendem uma a uma, numeradas"""
    n = len(sil)
    for k, z in enumerate(sil): X = x + (k - (n - 1) / 2) * w; on = P(u, ats[k], .2); rrect(im, X - w * .45, y - 70, X + w * .45, y + 70, 18, mix((60, 44, 64), ORANGE, on)); T(im, z, X, y, sz, INK if on > .5 else CREME, 'bold', 1, maxw=int(w * .82)); T(im, str(k + 1), X, y + 120, 64, ORANGE, 'anton', on)
def coracao(im, x, y, s, c=RED): p = [(x + 16 * 6 * s * math.sin(a) ** 3, y - 6 * s * (13 * math.cos(a) - 5 * math.cos(2 * a) - 2 * math.cos(3 * a) - math.cos(4 * a))) for a in np.linspace(0, 6.28, 40)]; poly(im, p, c)
